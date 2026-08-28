import logging
from uuid import UUID
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_utilisateur, get_db
from app.models.utilisateurs import Utilisateur
from app.models.favoris import Favori
from app.models.offres import OffreStage
from app.schemas.favori import FavoriOut

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/me", response_model=List[FavoriOut])
async def get_my_favoris(
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
):
    """Récupère tous les favoris de l'utilisateur connecté."""
    try:
        result = await db.execute(
            select(Favori)
            .where(Favori.utilisateur_id == current_user.id)
            .options(
                selectinload(Favori.offre).selectinload(OffreStage.entreprise)
            )
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des favoris: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur interne du serveur"
        )

@router.post("/offre/{offre_id}", response_model=FavoriOut, status_code=status.HTTP_201_CREATED)
async def add_favori(
    offre_id: UUID,
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    """Ajoute une offre aux favoris de l'utilisateur."""
    try:
        # 1. Vérifier que l'offre existe et est active
        offre_result = await db.execute(
            select(OffreStage).where(OffreStage.id == offre_id)
        )
        offre_obj = offre_result.scalar_one_or_none()
        if not offre_obj:
            logger.warning(f"Offre {offre_id} non trouvée")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Offre non trouvée"
            )
        if offre_obj.statut != "active":
            logger.warning(f"Tentative d'ajout d'une offre inactive {offre_id}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cette offre n'est plus disponible"
            )

        # 2. Vérifier que l'offre n'est pas déjà en favori
        existing = await db.execute(
            select(Favori).where(
                Favori.utilisateur_id == current_user.id,
                Favori.offre_id == offre_id
            )
        )
        if existing.scalar_one_or_none():
            logger.info(f"Offre {offre_id} déjà en favori pour l'utilisateur {current_user.id}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Offre déjà en favori"
            )

        # 3. Créer le favori
        favori = Favori(
            utilisateur_id=current_user.id,
            offre_id=offre_id
        )
        db.add(favori)
        await db.commit()
        await db.refresh(favori)

        # 4. Recharger avec la relation offre pour la réponse
        result = await db.execute(
            select(Favori)
            .where(Favori.id == favori.id)
            .options(selectinload(Favori.offre).selectinload(OffreStage.entreprise))
        )
        return result.scalar_one()

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors de l'ajout en favori: {e}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur interne du serveur"
        )

@router.delete("/offre/{offre_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_favori(
    offre_id: UUID,
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    """Supprime une offre des favoris de l'utilisateur."""
    try:
        result = await db.execute(
            select(Favori).where(
                Favori.utilisateur_id == current_user.id,
                Favori.offre_id == offre_id
            )
        )
        favori = result.scalar_one_or_none()
        if not favori:
            logger.warning(f"Favori non trouvé pour l'offre {offre_id} et l'utilisateur {current_user.id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Favori non trouvé"
            )

        await db.delete(favori)
        await db.commit()
        logger.info(f"Favori supprimé pour l'offre {offre_id} par l'utilisateur {current_user.id}")
        return
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors de la suppression du favori: {e}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur interne du serveur"
        )