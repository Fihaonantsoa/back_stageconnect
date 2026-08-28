from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional, List
from app.core.enums import StatutCandidature
from app.schemas.offre import OffreOut
from app.schemas.utilisateur import UtilisateurOut
from app.schemas.cv import CVOut
from app.schemas.entretien import EntretienOut

class CandidatureBase(BaseModel):
    cv_id: UUID | None = None
    lettre_motivation: str | None = None

class CandidatureCreate(CandidatureBase):
    pass

class CandidatureUpdate(BaseModel):
    statut: StatutCandidature | None = None
    note_interne: str | None = None

class CandidatureUpdateStatut(BaseModel):
    statut: StatutCandidature

class CandidatureOut(CandidatureBase):
    id: UUID
    utilisateur_id: UUID
    offre_id: UUID
    statut: StatutCandidature
    note_interne: str | None = None
    created_at: datetime
    updated_at: datetime
    # Relations (chargées par selectinload)
    offre: Optional[OffreOut] = None
    utilisateur: Optional[UtilisateurOut] = None
    cv: Optional[CVOut] = None
    entretiens: List[EntretienOut] = []

    class Config:
        from_attributes = True