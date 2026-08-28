from pydantic import BaseModel, EmailStr
from uuid import UUID
from datetime import datetime
from app.core.enums import TailleEntreprise, StatutCompte

class EntrepriseBase(BaseModel):
    nom_entreprise: str
    email: EmailStr
    secteur_activite: str | None = None
    taille_entreprise: TailleEntreprise | None = None
    adresse: str | None = None
    ville: str | None = None
    telephone: str | None = None
    site_web: str | None = None
    logo: str | None = None
    description: str | None = None

class EntrepriseCreate(EntrepriseBase):
    mot_de_passe: str

class EntrepriseUpdate(BaseModel):
    nom_entreprise: str | None = None
    email: EmailStr | None = None
    secteur_activite: str | None = None
    taille_entreprise: TailleEntreprise | None = None
    adresse: str | None = None
    ville: str | None = None
    telephone: str | None = None
    site_web: str | None = None
    logo: str | None = None
    description: str | None = None

class EntrepriseOut(EntrepriseBase):
    id: UUID
    verifiee: bool
    statut_compte: StatutCompte
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True