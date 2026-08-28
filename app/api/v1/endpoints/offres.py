from typing import Optional, List
from uuid import UUID
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_entreprise, get_current_utilisateur, get_db
from app.schemas.offre import OffreOut, OffreCreate, OffreUpdate
from app.models.offres import OffreStage
from app.models.entreprises import Entreprise
from app.crud.crud_offre import crud_offre
from app.core.enums import TypeStage, StatutOffre

router = APIRouter()

# ==================== PUBLIC ====================
@router.get("/", response_model=List[OffreOut])
async def get_offres(
    db: AsyncSession = Depends(get_db),
    domaine: Optional[str] = None,
    type_stage: Optional[str] = None,
    lieu: Optional[str] = None,
    date_debut_apres: Optional[date] = None,
    recherche: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
):
    """
    Liste des offres actives avec filtres optionnels.
    """
    query = select(OffreStage).where(OffreStage.statut == "active")
    
    if domaine:
        query = query.where(OffreStage.domaine.ilike(f"%{domaine}%"))
    if type_stage:
        try:
            type_stage_enum = TypeStage(type_stage)
            query = query.where(OffreStage.type_stage == type_stage_enum)
        except ValueError:
            pass
    if lieu:
        query = query.where(OffreStage.lieu.ilike(f"%{lieu}%"))
    if date_debut_apres:
        query = query.where(OffreStage.date_debut >= date_debut_apres)
    if recherche:
        query = query.where(
            or_(
                OffreStage.titre.ilike(f"%{recherche}%"),
                OffreStage.description.ilike(f"%{recherche}%"),
                OffreStage.domaine.ilike(f"%{recherche}%")
            )
        )
    
    query = query.options(selectinload(OffreStage.entreprise))  # ← charge l'entreprise
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()

@router.get("/{offre_id}", response_model=OffreOut)
async def get_offre_detail(
    offre_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(OffreStage)
        .where(OffreStage.id == offre_id)
        .options(selectinload(OffreStage.entreprise))
    )
    offre = result.scalar_one_or_none()
    if not offre:
        raise HTTPException(404, "Offre non trouvée")
    return offre


# ==================== ENTREPRISE ====================
@router.get("/entreprise/me", response_model=List[OffreOut])
async def get_my_offres(
    current_entreprise: Entreprise = Depends(get_current_entreprise),
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
):
    """
    Liste toutes les offres de l'entreprise connectée.
    """
    result = await db.execute(
        select(OffreStage)
        .where(OffreStage.entreprise_id == current_entreprise.id)
        .options(selectinload(OffreStage.entreprise))  # ← charge l'entreprise
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


@router.post("/", response_model=OffreOut, status_code=201)
async def create_offre(
    data: OffreCreate,
    current_entreprise: Entreprise = Depends(get_current_entreprise),
    db: AsyncSession = Depends(get_db),
):
    """
    Crée une nouvelle offre pour l'entreprise connectée.
    """
    offre_data = data.dict()
    offre_data["entreprise_id"] = current_entreprise.id
    new_offre = await crud_offre.create(db, obj_in=offre_data)
    # Recharger avec la relation entreprise pour la réponse
    result = await db.execute(
        select(OffreStage)
        .where(OffreStage.id == new_offre.id)
        .options(selectinload(OffreStage.entreprise))
    )
    return result.scalar_one()


@router.put("/{offre_id}", response_model=OffreOut)
async def update_offre(
    offre_id: UUID,
    data: OffreUpdate,
    current_entreprise: Entreprise = Depends(get_current_entreprise),
    db: AsyncSession = Depends(get_db),
):
    """
    Modifie une offre existante (uniquement si elle appartient à l'entreprise).
    """
    offre = await crud_offre.get(db, id=offre_id)
    if not offre:
        raise HTTPException(404, "Offre non trouvée")
    if offre.entreprise_id != current_entreprise.id:
        raise HTTPException(403, "Vous n'êtes pas autorisé à modifier cette offre")
    
    updated = await crud_offre.update(db, db_obj=offre, obj_in=data)
    # Recharger avec la relation entreprise
    result = await db.execute(
        select(OffreStage)
        .where(OffreStage.id == updated.id)
        .options(selectinload(OffreStage.entreprise))
    )
    return result.scalar_one()


@router.delete("/{offre_id}", status_code=204)
async def delete_offre(
    offre_id: UUID,
    current_entreprise: Entreprise = Depends(get_current_entreprise),
    db: AsyncSession = Depends(get_db),
):
    """
    Supprime une offre (uniquement si elle appartient à l'entreprise).
    """
    offre = await crud_offre.get(db, id=offre_id)
    if not offre:
        raise HTTPException(404, "Offre non trouvée")
    if offre.entreprise_id != current_entreprise.id:
        raise HTTPException(403, "Vous n'êtes pas autorisé à supprimer cette offre")
    
    await crud_offre.remove(db, id=offre_id)
    return