from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_utilisateur, get_db, get_current_admin
from app.schemas.utilisateur import UtilisateurOut, UtilisateurUpdate
from app.schemas.cv import CVOut, CVCreate, CVUpdate
from app.schemas.formation import FormationOut, FormationCreate, FormationUpdate
from app.schemas.experience import ExperienceOut, ExperienceCreate, ExperienceUpdate
from app.schemas.competence import (
    CompetenceOut, CompetenceCreate,
    UtilisateurCompetenceOut, UtilisateurCompetenceCreate, UtilisateurCompetenceUpdate
)
from app.crud.crud_utilisateur import crud_utilisateur
from app.crud.crud_cv import crud_cv
from app.crud.crud_formation import crud_formation
from app.crud.crud_experience import crud_experience
from app.crud.crud_competence import crud_competence
from app.crud.crud_utilisateur_competence import crud_utilisateur_competence
from app.core.security import hash_password
from app.models.utilisateurs import Utilisateur

from app.models.admins import Admin
from app.models.competences import Competence
from app.core.exceptions import AppException

router = APIRouter()

router = APIRouter()

# ==================== PROFIL ====================
@router.get("/me", response_model=UtilisateurOut)
async def get_me(current_user: Utilisateur = Depends(get_current_utilisateur)):
    return current_user

@router.put("/me", response_model=UtilisateurOut)
async def update_me(
    data: UtilisateurUpdate,
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    if data.mot_de_passe:
        data.mot_de_passe = hash_password(data.mot_de_passe)
    updated = await crud_utilisateur.update(db, db_obj=current_user, obj_in=data)
    return updated

@router.delete("/me", status_code=204)
async def delete_me(
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    current_user.statut_compte = "supprime"
    await db.commit()
    return

# ==================== CV ====================
@router.get("/me/cvs", response_model=List[CVOut])
async def get_my_cvs(
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    return await crud_cv.get_by_user(db, current_user.id)

@router.post("/me/cvs", response_model=CVOut, status_code=201)
async def create_cv(
    data: CVCreate,
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    cv_data = data.dict()
    cv_data["utilisateur_id"] = current_user.id
    new_cv = await crud_cv.create(db, obj_in=cv_data)
    # Si c'est le principal, désactiver les autres
    if new_cv.est_principal:
        await crud_cv.set_principal(db, new_cv.id, current_user.id)
    return new_cv

@router.put("/me/cvs/{cv_id}", response_model=CVOut)
async def update_cv(
    cv_id: UUID,
    data: CVUpdate,
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    db_cv = await crud_cv.get(db, id=cv_id)
    if not db_cv or db_cv.utilisateur_id != current_user.id:
        raise HTTPException(404, "CV non trouvé")
    updated = await crud_cv.update(db, db_obj=db_cv, obj_in=data)
    # Si on met à jour est_principal à True, gérer les autres
    if data.est_principal is True:
        await crud_cv.set_principal(db, cv_id, current_user.id)
    return updated

@router.delete("/me/cvs/{cv_id}", status_code=204)
async def delete_cv(
    cv_id: UUID,
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    db_cv = await crud_cv.get(db, id=cv_id)
    if not db_cv or db_cv.utilisateur_id != current_user.id:
        raise HTTPException(404, "CV non trouvé")
    await crud_cv.remove(db, id=cv_id)
    return

# ==================== FORMATIONS ====================
@router.get("/me/formations", response_model=List[FormationOut])
async def get_my_formations(
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    return await crud_formation.get_by_user(db, current_user.id)

@router.post("/me/formations", response_model=FormationOut, status_code=201)
async def create_formation(
    data: FormationCreate,
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    form_data = data.dict()
    form_data["utilisateur_id"] = current_user.id
    return await crud_formation.create(db, obj_in=form_data)

@router.put("/me/formations/{formation_id}", response_model=FormationOut)
async def update_formation(
    formation_id: UUID,
    data: FormationUpdate,
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    db_form = await crud_formation.get(db, id=formation_id)
    if not db_form or db_form.utilisateur_id != current_user.id:
        raise HTTPException(404, "Formation non trouvée")
    return await crud_formation.update(db, db_obj=db_form, obj_in=data)

@router.delete("/me/formations/{formation_id}", status_code=204)
async def delete_formation(
    formation_id: UUID,
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    db_form = await crud_formation.get(db, id=formation_id)
    if not db_form or db_form.utilisateur_id != current_user.id:
        raise HTTPException(404, "Formation non trouvée")
    await crud_formation.remove(db, id=formation_id)
    return

# ==================== EXPERIENCES ====================
@router.get("/me/experiences", response_model=List[ExperienceOut])
async def get_my_experiences(
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    return await crud_experience.get_by_user(db, current_user.id)

@router.post("/me/experiences", response_model=ExperienceOut, status_code=201)
async def create_experience(
    data: ExperienceCreate,
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    exp_data = data.dict()
    exp_data["utilisateur_id"] = current_user.id
    return await crud_experience.create(db, obj_in=exp_data)

@router.put("/me/experiences/{experience_id}", response_model=ExperienceOut)
async def update_experience(
    experience_id: UUID,
    data: ExperienceUpdate,
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    db_exp = await crud_experience.get(db, id=experience_id)
    if not db_exp or db_exp.utilisateur_id != current_user.id:
        raise HTTPException(404, "Expérience non trouvée")
    return await crud_experience.update(db, db_obj=db_exp, obj_in=data)

@router.delete("/me/experiences/{experience_id}", status_code=204)
async def delete_experience(
    experience_id: UUID,
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    db_exp = await crud_experience.get(db, id=experience_id)
    if not db_exp or db_exp.utilisateur_id != current_user.id:
        raise HTTPException(404, "Expérience non trouvée")
    await crud_experience.remove(db, id=experience_id)
    return


# ---------- Compétences (globales) ----------
@router.get("/competences", response_model=List[CompetenceOut])
async def get_all_competences(
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
):
    """Liste toutes les compétences disponibles."""
    return await crud_competence.get_multi(db, skip=skip, limit=limit)

@router.post("/competences", response_model=CompetenceOut, status_code=201)
async def create_competence(
    data: CompetenceCreate,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),  # Seul admin peut créer
):
    """Crée une nouvelle compétence (admin uniquement)."""
    existing = await crud_competence.get_by_nom(db, data.nom)
    if existing:
        raise HTTPException(400, "Compétence déjà existante")
    return await crud_competence.create(db, obj_in=data)

# ---------- Compétences de l'utilisateur connecté ----------
@router.get("/me/competences", response_model=List[UtilisateurCompetenceOut])
async def get_my_competences(
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    """Liste les compétences du candidat connecté."""
    user_competences = await crud_utilisateur_competence.get_by_user(db, current_user.id)
    # Enrichir avec les détails de la compétence
    result = []
    for uc in user_competences:
        competence = await crud_competence.get(db, id=uc.competence_id)
        if competence:
            uc.competence = competence
        result.append(uc)
    return result

@router.post("/me/competences", response_model=UtilisateurCompetenceOut, status_code=201)
async def add_competence_to_user(
    data: UtilisateurCompetenceCreate,
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    """Associe une compétence au candidat connecté."""
    # Vérifier que la compétence existe
    competence = await crud_competence.get(db, id=data.competence_id)
    if not competence:
        raise HTTPException(404, "Compétence non trouvée")
    # Vérifier si déjà associée
    existing = await crud_utilisateur_competence.get_by_user_and_competence(
        db, current_user.id, data.competence_id
    )
    if existing:
        raise HTTPException(400, "Compétence déjà ajoutée")
    # Créer l'association
    uc_data = {
        "utilisateur_id": current_user.id,
        "competence_id": data.competence_id,
        "niveau": data.niveau
    }
    new_uc = await crud_utilisateur_competence.create(db, obj_in=uc_data)
    # Ajouter les détails de la compétence
    new_uc.competence = competence
    return new_uc

@router.put("/me/competences/{competence_id}", response_model=UtilisateurCompetenceOut)
async def update_user_competence(
    competence_id: UUID,
    data: UtilisateurCompetenceUpdate,
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    """Modifie le niveau d'une compétence associée au candidat."""
    uc = await crud_utilisateur_competence.get_by_user_and_competence(
        db, current_user.id, competence_id
    )
    if not uc:
        raise HTTPException(404, "Compétence non associée à cet utilisateur")
    updated = await crud_utilisateur_competence.update(db, db_obj=uc, obj_in=data)
    # Ajouter les détails de la compétence
    competence = await crud_competence.get(db, id=competence_id)
    if competence:
        updated.competence = competence
    return updated

@router.delete("/me/competences/{competence_id}", status_code=204)
async def remove_competence_from_user(
    competence_id: UUID,
    current_user: Utilisateur = Depends(get_current_utilisateur),
    db: AsyncSession = Depends(get_db),
):
    """Supprime une compétence associée au candidat."""
    # Suppression directe (car clé primaire composite)
    removed = await crud_utilisateur_competence.remove_by_user_and_competence(
        db, current_user.id, competence_id
    )
    if not removed:
        raise HTTPException(404, "Compétence non associée à cet utilisateur")
    return