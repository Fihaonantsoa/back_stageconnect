from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.core.database import get_db
from app.api.deps import get_current_entreprise
from app.models.entreprises import Entreprise
from app.schemas.entreprise import EntrepriseUpdate, EntrepriseOut
from app.schemas.offre import OffreCreate, OffreUpdate, OffreOut
from app.crud.crud_entreprise import crud_entreprise
from app.crud.crud_offre import crud_offre
from app.core.security import hash_password

router = APIRouter()

# ---- Profil ----
@router.get("/me", response_model=EntrepriseOut)
async def get_my_entreprise_profile(current_user: Entreprise = Depends(get_current_entreprise)):
    return current_user

@router.put("/me", response_model=EntrepriseOut)
async def update_my_entreprise_profile(
    data: EntrepriseUpdate,
    current_user: Entreprise = Depends(get_current_entreprise),
    db: AsyncSession = Depends(get_db),
):
    update_data = data.dict(exclude_unset=True)
    if "mot_de_passe" in update_data:
        update_data["mot_de_passe"] = hash_password(update_data["mot_de_passe"])
    updated = await crud_entreprise.update(db, db_obj=current_user, obj_in=update_data)
    return updated

@router.delete("/me", status_code=204)
async def delete_my_entreprise_account(
    current_user: Entreprise = Depends(get_current_entreprise),
    db: AsyncSession = Depends(get_db),
):
    current_user.statut_compte = 'supprime'
    await db.commit()
    return None

# ---- Offres ----
@router.get("/me/offres", response_model=list[OffreOut])
async def get_my_offres(
    current_user: Entreprise = Depends(get_current_entreprise),
    db: AsyncSession = Depends(get_db),
):
    return await crud_offre.get_by_entreprise(db, current_user.id)

@router.post("/me/offres", response_model=OffreOut, status_code=201)
async def create_offre(
    data: OffreCreate,
    current_user: Entreprise = Depends(get_current_entreprise),
    db: AsyncSession = Depends(get_db),
):
    # On ajoute l'entreprise_id
    offre_data = data.dict()
    offre_data["entreprise_id"] = current_user.id
    # Par défaut le statut est 'brouillon' (défini dans le modèle)
    return await crud_offre.create(db, obj_in=offre_data)

@router.put("/me/offres/{offre_id}", response_model=OffreOut)
async def update_offre(
    offre_id: UUID,
    data: OffreUpdate,
    current_user: Entreprise = Depends(get_current_entreprise),
    db: AsyncSession = Depends(get_db),
):
    offre = await crud_offre.get(db, id=offre_id)
    if not offre or offre.entreprise_id != current_user.id:
        raise HTTPException(status_code=404, detail="Offre non trouvée")
    return await crud_offre.update(db, db_obj=offre, obj_in=data)

@router.delete("/me/offres/{offre_id}", status_code=204)
async def delete_offre(
    offre_id: UUID,
    current_user: Entreprise = Depends(get_current_entreprise),
    db: AsyncSession = Depends(get_db),
):
    offre = await crud_offre.get(db, id=offre_id)
    if not offre or offre.entreprise_id != current_user.id:
        raise HTTPException(status_code=404, detail="Offre non trouvée")
    await crud_offre.remove(db, id=offre_id)
    return None

@router.patch("/me/offres/{offre_id}/publish", response_model=OffreOut)
async def publish_offre(
    offre_id: UUID,
    current_user: Entreprise = Depends(get_current_entreprise),
    db: AsyncSession = Depends(get_db),
):
    offre = await crud_offre.get(db, id=offre_id)
    if not offre or offre.entreprise_id != current_user.id:
        raise HTTPException(status_code=404, detail="Offre non trouvée")
    if offre.statut != 'brouillon':
        raise HTTPException(status_code=400, detail="Seule une offre en brouillon peut être publiée")
    offre.statut = 'active'
    await db.commit()
    await db.refresh(offre)
    return offre