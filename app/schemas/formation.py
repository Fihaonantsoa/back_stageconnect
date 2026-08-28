from pydantic import BaseModel
from uuid import UUID
from datetime import date

class FormationBase(BaseModel):
    etablissement: str
    diplome: str | None = None
    domaine: str | None = None
    date_debut: date | None = None
    date_fin: date | None = None
    description: str | None = None

class FormationCreate(FormationBase):
    pass

class FormationUpdate(FormationBase):
    pass

class FormationOut(FormationBase):
    id: UUID
    utilisateur_id: UUID

    class Config:
        from_attributes = True