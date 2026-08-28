import logging
from uuid import UUID
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_admin, get_db, get_current_super_admin
from app.models.utilisateurs import Utilisateur
from app.models.entreprises import Entreprise
from app.models.offres import OffreStage
from app.models.candidatures import Candidature
from app.models.admins import Admin
from app.models.competences import Competence
from app.schemas.utilisateur import UtilisateurOut, UtilisateurUpdate
from app.schemas.entreprise import EntrepriseOut, EntrepriseUpdate
from app.schemas.offre import OffreOut, OffreUpdate
from app.schemas.competence import CompetenceOut, CompetenceCreate, CompetenceUpdate
from app.schemas.admin import AdminCreate, AdminOut
from app.crud.crud_utilisateur import crud_utilisateur
from app.crud.crud_entreprise import crud_entreprise
from app.crud.crud_offre import crud_offre
from app.crud.crud_competence import crud_competence
from app.crud.crud_admin import crud_admin
from app.core.enums import StatutCompte, StatutOffre, RoleAdmin
from app.core.security import hash_password
from app.core.config import settings
from app.schemas.admin import StatutUpdate

logger = logging.getLogger(__name__)

router = APIRouter()

# ====================================================================
# ROUTE PROVISOIRE : Création d'un admin sans token (avec clé secrète)
# ====================================================================
# @router.post("/register-admin", response_model=AdminOut, status_code=201)
# async def register_admin_provisoire(
#     data: AdminCreate,
#     db: AsyncSession = Depends(get_db),
#     secret_key: str = Header(..., alias="X-Admin-Secret"),
# ):
#     """
#     Route PROVISOIRE : crée un administrateur sans token.
#     Nécessite un header 'X-Admin-Secret' avec la valeur définie dans .env.
#     À SUPPRIMER après la création du premier admin.
#     """
#     # # Vérifier la clé secrète
#     # if secret_key != settings.ADMIN_REGISTER_SECRET:
#     #     raise HTTPException(status_code=403, detail="Clé secrète invalide")

#     # Vérifier si l'email existe déjà
#     existing = await crud_admin.get_by_email(db, data.email)
#     if existing:
#         raise HTTPException(status_code=400, detail="Un admin avec cet email existe déjà")

#     # Hacher le mot de passe
#     hashed = hash_password(data.mot_de_passe)
#     admin_data = data.dict(exclude={"mot_de_passe"})
#     admin_data["mot_de_passe"] = hashed
#     # Le rôle par défaut est moderateur, sauf si spécifié
#     if "role" not in admin_data or admin_data["role"] is None:
#         admin_data["role"] = RoleAdmin.moderateur

#     new_admin = await crud_admin.create(db, obj_in=admin_data)
#     return new_admin


# ====================================================================
# ROUTE PROTÉGÉE : Création d'un admin (réservé aux super_admin)
# ====================================================================
@router.post("/admins", response_model=AdminOut, status_code=201)
async def create_admin(
    data: AdminCreate,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_super_admin),
):
    """
    Crée un nouvel administrateur.
    Seul un super_admin peut en créer un autre.
    """
    # Vérifier si l'email existe déjà
    existing = await crud_admin.get_by_email(db, data.email)
    if existing:
        raise HTTPException(status_code=400, detail="Un admin avec cet email existe déjà")

    # Hacher le mot de passe
    hashed = hash_password(data.mot_de_passe)
    admin_data = data.dict(exclude={"mot_de_passe"})
    admin_data["mot_de_passe"] = hashed
    if "role" not in admin_data or admin_data["role"] is None:
        admin_data["role"] = RoleAdmin.moderateur

    new_admin = await crud_admin.create(db, obj_in=admin_data)
    return new_admin


# ====================================================================
# STATISTIQUES
# ====================================================================
@router.get("/stats")
async def get_admin_stats(
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """Retourne les statistiques générales pour l'admin."""
    total_utilisateurs = await db.scalar(select(func.count()).select_from(Utilisateur))
    utilisateurs_actifs = await db.scalar(
        select(func.count()).select_from(Utilisateur).where(Utilisateur.statut_compte == StatutCompte.actif)
    )
    utilisateurs_suspendus = await db.scalar(
        select(func.count()).select_from(Utilisateur).where(Utilisateur.statut_compte == StatutCompte.suspendu)
    )

    total_entreprises = await db.scalar(select(func.count()).select_from(Entreprise))
    entreprises_verifiees = await db.scalar(
        select(func.count()).select_from(Entreprise).where(Entreprise.verifiee == True)
    )
    entreprises_non_verifiees = await db.scalar(
        select(func.count()).select_from(Entreprise).where(Entreprise.verifiee == False)
    )

    total_offres = await db.scalar(select(func.count()).select_from(OffreStage))
    offres_actives = await db.scalar(
        select(func.count()).select_from(OffreStage).where(OffreStage.statut == StatutOffre.active)
    )
    offres_brouillon = await db.scalar(
        select(func.count()).select_from(OffreStage).where(OffreStage.statut == StatutOffre.brouillon)
    )

    total_candidatures = await db.scalar(select(func.count()).select_from(Candidature))

    return {
        "utilisateurs": {
            "total": total_utilisateurs or 0,
            "actifs": utilisateurs_actifs or 0,
            "suspendus": utilisateurs_suspendus or 0,
        },
        "entreprises": {
            "total": total_entreprises or 0,
            "verifiees": entreprises_verifiees or 0,
            "non_verifiees": entreprises_non_verifiees or 0,
        },
        "offres": {
            "total": total_offres or 0,
            "actives": offres_actives or 0,
            "brouillons": offres_brouillon or 0,
        },
        "candidatures": {
            "total": total_candidatures or 0,
        },
    }


# ====================================================================
# GESTION UTILISATEURS
# ====================================================================
@router.get("/utilisateurs", response_model=List[UtilisateurOut])
async def get_all_utilisateurs(
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
    skip: int = 0,
    limit: int = 100,
    statut: Optional[str] = None,
):
    """Liste tous les utilisateurs (candidats)."""
    query = select(Utilisateur)
    if statut:
        query = query.where(Utilisateur.statut_compte == statut)
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.patch("/utilisateurs/{user_id}/statut", response_model=UtilisateurOut)
async def suspendre_utilisateur(
    user_id: UUID,
    data: StatutUpdate,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """Suspend ou réactive un utilisateur."""
    user = await crud_utilisateur.get(db, id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    user.statut_compte = data.statut
    await db.commit()
    await db.refresh(user)
    return user


# ====================================================================
# GESTION ENTREPRISES
# ====================================================================
@router.get("/entreprises", response_model=List[EntrepriseOut])
async def get_all_entreprises(
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
    skip: int = 0,
    limit: int = 100,
    verifiee: Optional[bool] = None,
    statut: Optional[str] = None,  # ← ajout du paramètre
):
    query = select(Entreprise)
    if verifiee is not None:
        query = query.where(Entreprise.verifiee == verifiee)
    if statut:
        query = query.where(Entreprise.statut_compte == statut)
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.patch("/entreprises/{entreprise_id}/verify", response_model=EntrepriseOut)
async def verify_entreprise(
    entreprise_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """Valide une entreprise."""
    entreprise = await crud_entreprise.get(db, id=entreprise_id)
    if not entreprise:
        raise HTTPException(status_code=404, detail="Entreprise non trouvée")
    entreprise.verifiee = True
    await db.commit()
    await db.refresh(entreprise)
    return entreprise


@router.patch("/entreprises/{entreprise_id}/statut", response_model=EntrepriseOut)
async def suspendre_entreprise(
    entreprise_id: UUID,
    data: StatutUpdate,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """Suspend ou réactive une entreprise."""
    entreprise = await crud_entreprise.get(db, id=entreprise_id)
    if not entreprise:
        raise HTTPException(status_code=404, detail="Entreprise non trouvée")
    entreprise.statut_compte = data.statut
    await db.commit()
    await db.refresh(entreprise)
    return entreprise


# ====================================================================
# MODÉRATION OFFRES
# ====================================================================
@router.get("/offres", response_model=List[OffreOut])
async def get_all_offres(
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
    skip: int = 0,
    limit: int = 100,
    statut: Optional[str] = None,
):
    """Liste toutes les offres pour modération."""
    query = select(OffreStage).options(selectinload(OffreStage.entreprise))
    if statut:
        query = query.where(OffreStage.statut == statut)
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.patch("/offres/{offre_id}/statut", response_model=OffreOut)
async def moderate_offre(
    offre_id: UUID,
    statut: StatutOffre,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """Modère une offre (activer, fermer, etc.)."""
    offre = await crud_offre.get(db, id=offre_id)
    if not offre:
        raise HTTPException(status_code=404, detail="Offre non trouvée")
    offre.statut = statut
    await db.commit()
    await db.refresh(offre)
    return offre


# ====================================================================
# GESTION COMPÉTENCES (Admin)
# ====================================================================
@router.get("/competences", response_model=List[CompetenceOut])
async def get_all_competences_admin(
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
    skip: int = 0,
    limit: int = 100,
):
    """Liste toutes les compétences (admin)."""
    return await crud_competence.get_multi(db, skip=skip, limit=limit)


@router.post("/competences", response_model=CompetenceOut, status_code=201)
async def create_competence_admin(
    data: CompetenceCreate,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """Crée une nouvelle compétence."""
    existing = await crud_competence.get_by_nom(db, data.nom)
    if existing:
        raise HTTPException(status_code=400, detail="Compétence déjà existante")
    return await crud_competence.create(db, obj_in=data)


@router.put("/competences/{competence_id}", response_model=CompetenceOut)
async def update_competence_admin(
    competence_id: UUID,
    data: CompetenceUpdate,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """Modifie une compétence existante."""
    competence = await crud_competence.get(db, id=competence_id)
    if not competence:
        raise HTTPException(status_code=404, detail="Compétence non trouvée")
    return await crud_competence.update(db, db_obj=competence, obj_in=data)


@router.delete("/competences/{competence_id}", status_code=204)
async def delete_competence_admin(
    competence_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """Supprime une compétence."""
    competence = await crud_competence.get(db, id=competence_id)
    if not competence:
        raise HTTPException(status_code=404, detail="Compétence non trouvée")
    await crud_competence.remove(db, id=competence_id)
    return