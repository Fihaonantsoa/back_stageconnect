from pydantic import BaseModel, Field
from uuid import UUID
from app.core.enums import NiveauCompetence

# Compétence (table principale)
class CompetenceBase(BaseModel):
    nom: str = Field(..., min_length=2, max_length=100)

class CompetenceCreate(CompetenceBase):
    pass

class CompetenceUpdate(BaseModel):
    nom: str | None = Field(None, min_length=2, max_length=100)

class CompetenceOut(CompetenceBase):
    id: UUID

    class Config:
        from_attributes = True

# Table de liaison UtilisateurCompetence
class UtilisateurCompetenceBase(BaseModel):
    utilisateur_id: UUID
    competence_id: UUID
    niveau: NiveauCompetence | None = None

class UtilisateurCompetenceCreate(BaseModel):
    competence_id: UUID = Field(..., description="ID de la compétence à associer")
    niveau: NiveauCompetence | None = None

class UtilisateurCompetenceUpdate(BaseModel):
    niveau: NiveauCompetence | None = None

class UtilisateurCompetenceOut(BaseModel):
    utilisateur_id: UUID
    competence_id: UUID
    niveau: NiveauCompetence | None = None
    competence: CompetenceOut | None = None  # pour enrichir la réponse

    class Config:
        from_attributes = True