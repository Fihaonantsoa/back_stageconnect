from pydantic import BaseModel
from uuid import UUID
from datetime import date

class ExperienceBase(BaseModel):
    entreprise_nom: str | None = None
    poste: str | None = None
    date_debut: date | None = None
    date_fin: date | None = None
    description: str | None = None

class ExperienceCreate(ExperienceBase):
    pass

class ExperienceUpdate(ExperienceBase):
    pass

class ExperienceOut(ExperienceBase):
    id: UUID
    utilisateur_id: UUID

    class Config:
        from_attributes = True