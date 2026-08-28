import logging
from uuid import UUID
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user, get_current_utilisateur, get_current_entreprise, get_db
from app.schemas.candidature import CandidatureOut, CandidatureCreate, CandidatureUpdateStatut
from app.schemas.entretien import EntretienCreate, EntretienOut
from app.crud.crud_candidature import crud_candidature
from app.crud.crud_offre import crud_offre
from app.crud.crud_entretien import crud_entretien
from app.crud.crud_utilisateur import crud_utilisateur
from app.crud.crud_cv import crud_cv
from app.models.candidatures import Candidature
from app.models.offres import OffreStage
from app.models.utilisateurs import Utilisateur
from app.models.entreprises import Entreprise
from app.services.notification_service import (
    create_notification,
    format_status_change_message,
    format_entretien_message,
    format_nouvelle_candidature_message,
)

logger = logging.getLogger(__name__)

router = APIRouter()

# ==================== CANDIDAT ====================
@router.get("/me", response_model=List[CandidatureOut])
async def get_my_candidatures(
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
):
    """Liste toutes les candidatures du candidat connecté."""
    result = await db.execute(
        select(Candidature)
        .where(Candidature.utilisateur_id == current_user.id)
        .options(
            selectinload(Candidature.offre).selectinload(OffreStage.entreprise),
            selectinload(Candidature.utilisateur),
            selectinload(Candidature.cv),
            selectinload(Candidature.entretiens)
        )
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


@router.post("/offre/{offre_id}", response_model=CandidatureOut, status_code=status.HTTP_201_CREATED)
async def postuler(
    offre_id: UUID,
    data: CandidatureCreate,
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    """
    Postule à une offre de stage.
    """
    try:
        offre = await crud_offre.get(db, id=offre_id)
        if not offre:
            logger.warning(f"Offre {offre_id} non trouvée")
            raise HTTPException(status_code=404, detail="Offre non trouvée")
        if offre.statut != "active":
            logger.warning(f"Tentative de postuler à une offre inactive {offre_id}")
            raise HTTPException(status_code=400, detail="Cette offre n'est plus disponible")

        existing = await db.execute(
            select(Candidature).where(
                Candidature.utilisateur_id == current_user.id,
                Candidature.offre_id == offre_id
            )
        )
        if existing.scalar_one_or_none():
            logger.info(f"L'utilisateur {current_user.id} a déjà postulé à l'offre {offre_id}")
            raise HTTPException(status_code=400, detail="Vous avez déjà postulé à cette offre")

        if data.cv_id:
            cv = await crud_cv.get(db, id=data.cv_id)
            if not cv:
                raise HTTPException(status_code=400, detail="CV non trouvé")
            if cv.utilisateur_id != current_user.id:
                raise HTTPException(status_code=403, detail="Ce CV ne vous appartient pas")

        cand_data = data.dict(exclude={"cv_id"}, exclude_none=True)
        cand_data["utilisateur_id"] = current_user.id
        cand_data["offre_id"] = offre_id
        cand_data["statut"] = "en_attente"
        if data.cv_id:
            cand_data["cv_id"] = data.cv_id

        new_cand = await crud_candidature.create(db, obj_in=cand_data)

        # ✅ Notification pour l'entreprise (avec helper)
        contenu = format_nouvelle_candidature_message(
            current_user.prenom, current_user.nom, offre.titre
        )
        await create_notification(
            db=db,
            destinataire_id=offre.entreprise_id,
            destinataire_type="entreprise",
            type="nouvelle_candidature",
            contenu=contenu
        )

        logger.info(f"Candidature créée {new_cand.id} pour l'offre {offre_id} par l'utilisateur {current_user.id}")

        result = await db.execute(
            select(Candidature)
            .where(Candidature.id == new_cand.id)
            .options(
                selectinload(Candidature.offre).selectinload(OffreStage.entreprise),
                selectinload(Candidature.utilisateur)
            )
        )
        return result.scalar_one()

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors de la candidature à l'offre {offre_id} : {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail="Erreur interne du serveur")


# ==================== ENTREPRISE ====================
@router.get("/entreprise", response_model=List[CandidatureOut])
async def get_candidatures_recues(
    current_entreprise: Entreprise = Depends(get_current_entreprise),
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    statut: Optional[str] = None,
):
    """Liste toutes les candidatures reçues par l'entreprise."""
    query = (
        select(Candidature)
        .join(OffreStage)
        .where(OffreStage.entreprise_id == current_entreprise.id)
        .options(
            selectinload(Candidature.offre).selectinload(OffreStage.entreprise),
            selectinload(Candidature.utilisateur),
            selectinload(Candidature.cv),
            selectinload(Candidature.entretiens)
        )
    )
    if statut:
        query = query.where(Candidature.statut == statut)
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.patch("/{candidature_id}/statut", response_model=CandidatureOut)
async def changer_statut_candidature(
    candidature_id: UUID,
    data: CandidatureUpdateStatut,
    current_entreprise: Entreprise = Depends(get_current_entreprise),
    db: AsyncSession = Depends(get_db),
):
    """Change le statut d'une candidature."""
    cand = await crud_candidature.get(db, id=candidature_id)
    if not cand:
        raise HTTPException(404, "Candidature non trouvée")

    offre = await crud_offre.get(db, id=cand.offre_id)
    if offre.entreprise_id != current_entreprise.id:
        raise HTTPException(403, "Vous n'êtes pas autorisé à modifier cette candidature")

    utilisateur = await crud_utilisateur.get(db, id=cand.utilisateur_id)
    ancien_statut = cand.statut
    cand.statut = data.statut
    await db.commit()
    await db.refresh(cand)

    # ✅ Notification pour le candidat (avec helper)
    if utilisateur and ancien_statut != data.statut:
        contenu = format_status_change_message(offre.titre, ancien_statut, data.statut)
        await create_notification(
            db=db,
            destinataire_id=utilisateur.id,
            destinataire_type="utilisateur",
            type="changement_statut",
            contenu=contenu
        )

    # Recharger les relations pour la réponse
    result = await db.execute(
        select(Candidature)
        .where(Candidature.id == candidature_id)
        .options(
            selectinload(Candidature.offre).selectinload(OffreStage.entreprise),
            selectinload(Candidature.utilisateur),
            selectinload(Candidature.cv),
            selectinload(Candidature.entretiens)
        )
    )
    return result.scalar_one()


# ==================== ENTRETIENS ====================
@router.post("/{candidature_id}/entretien", response_model=EntretienOut, status_code=201)
async def planifier_entretien(
    candidature_id: UUID,
    data: EntretienCreate,
    current_entreprise: Entreprise = Depends(get_current_entreprise),
    db: AsyncSession = Depends(get_db),
):
    """Planifie un entretien pour une candidature."""
    cand = await crud_candidature.get(db, id=candidature_id)
    if not cand:
        raise HTTPException(404, "Candidature non trouvée")

    offre = await crud_offre.get(db, id=cand.offre_id)
    if offre.entreprise_id != current_entreprise.id:
        raise HTTPException(403, "Vous n'êtes pas autorisé à planifier un entretien")

    ent_data = data.dict()
    ent_data["candidature_id"] = candidature_id
    ent_data["statut"] = "planifie"
    new_ent = await crud_entretien.create(db, obj_in=ent_data)

    cand.statut = "entretien"
    await db.commit()

    # ✅ Notification pour le candidat (avec helper)
    utilisateur = await crud_utilisateur.get(db, id=cand.utilisateur_id)
    if utilisateur:
        date_str = data.date_entretien.strftime('%d/%m/%Y à %H:%M')
        contenu = format_entretien_message(offre.titre, date_str)
        await create_notification(
            db=db,
            destinataire_id=utilisateur.id,
            destinataire_type="utilisateur",
            type="entretien",
            contenu=contenu
        )

    return new_ent


# ==================== DÉTAIL (candidat ou entreprise) ====================
@router.get("/{candidature_id}", response_model=CandidatureOut)
async def get_candidature_detail(
    candidature_id: UUID,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Récupère les détails d'une candidature (pour le candidat ou l'entreprise)."""
    result = await db.execute(
        select(Candidature)
        .where(Candidature.id == candidature_id)
        .options(
            selectinload(Candidature.offre).selectinload(OffreStage.entreprise),
            selectinload(Candidature.utilisateur),
            selectinload(Candidature.cv),
            selectinload(Candidature.entretiens)
        )
    )
    cand = result.scalar_one_or_none()
    if not cand:
        raise HTTPException(404, "Candidature non trouvée")

    # Déterminer le type d'utilisateur
    if hasattr(current_user, 'prenom'):  # Utilisateur
        if cand.utilisateur_id != current_user.id:
            raise HTTPException(403, "Vous n'êtes pas autorisé à voir cette candidature")
    elif hasattr(current_user, 'nom_entreprise'):  # Entreprise
        if cand.offre is None or cand.offre.entreprise_id != current_user.id:
            raise HTTPException(403, "Vous n'êtes pas autorisé à voir cette candidature")
    else:
        raise HTTPException(403, "Accès refusé")

    return cand