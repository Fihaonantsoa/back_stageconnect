from pydantic import BaseModel
from uuid import UUID
from datetime import date, datetime
from decimal import Decimal
from app.core.enums import TypeStage, StatutOffre
from app.schemas.entreprise import EntrepriseOut  # à importer

class OffreBase(BaseModel):
    titre: str
    description: str
    domaine: str | None = None
    type_stage: TypeStage | None = None
    competences_requises: str | None = None
    duree_mois: int | None = None
    date_debut: date | None = None
    date_limite_candidature: date | None = None
    lieu: str | None = None
    remunere: bool = False
    remuneration_montant: Decimal | None = None
    nombre_postes: int = 1

class OffreCreate(OffreBase):
    pass

class OffreUpdate(BaseModel):
    titre: str | None = None
    description: str | None = None
    domaine: str | None = None
    type_stage: TypeStage | None = None
    competences_requises: str | None = None
    duree_mois: int | None = None
    date_debut: date | None = None
    date_limite_candidature: date | None = None
    lieu: str | None = None
    remunere: bool | None = None
    remuneration_montant: Decimal | None = None
    nombre_postes: int | None = None
    statut: StatutOffre | None = None

class OffreOut(OffreBase):
    id: UUID
    entreprise_id: UUID
    entreprise: EntrepriseOut | None = None  # ← NOUVEAU : objet entreprise complet
    statut: StatutOffre
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True