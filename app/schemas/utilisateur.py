from pydantic import BaseModel, EmailStr, Field
from datetime import date, datetime
from uuid import UUID
from app.core.enums import StatutCompte, NiveauCompetence

# ---------- Base ----------
class UtilisateurBase(BaseModel):
    nom: str
    prenom: str
    email: EmailStr
    telephone: str | None = None
    date_naissance: date | None = None
    adresse: str | None = None
    ville: str | None = None
    niveau_etude: str | None = None
    etablissement: str | None = None
    domaine_recherche: str | None = None
    photo_profil: str | None = None
    bio: str | None = None

# ---------- Création (inscription) ----------
class UtilisateurCreate(UtilisateurBase):
    mot_de_passe: str = Field(..., min_length=8)

# ---------- Mise à jour ----------
class UtilisateurUpdate(BaseModel):
    nom: str | None = None
    prenom: str | None = None
    telephone: str | None = None
    date_naissance: date | None = None
    adresse: str | None = None
    ville: str | None = None
    niveau_etude: str | None = None
    etablissement: str | None = None
    domaine_recherche: str | None = None
    photo_profil: str | None = None
    bio: str | None = None
    mot_de_passe: str | None = Field(None, min_length=8)

# ---------- Sortie (réponse API) ----------
class UtilisateurOut(UtilisateurBase):
    id: UUID
    statut_compte: StatutCompte
    email_verifie: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True  # pour ORM (SQLAlchemy)