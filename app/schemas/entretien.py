from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from app.core.enums import TypeEntretien, StatutEntretien

class EntretienBase(BaseModel):
    date_entretien: datetime
    lieu_ou_lien: str | None = None
    type_entretien: TypeEntretien | None = None
    notes: str | None = None

class EntretienCreate(EntretienBase):
    pass

class EntretienUpdate(BaseModel):
    date_entretien: datetime | None = None
    lieu_ou_lien: str | None = None
    type_entretien: TypeEntretien | None = None
    statut: StatutEntretien | None = None
    notes: str | None = None

class EntretienOut(EntretienBase):
    id: UUID
    candidature_id: UUID
    statut: StatutEntretien
    created_at: datetime

    class Config:
        from_attributes = True