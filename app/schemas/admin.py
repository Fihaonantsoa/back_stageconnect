from pydantic import BaseModel, EmailStr
from uuid import UUID
from datetime import datetime
from app.core.enums import RoleAdmin, StatutCompte

class AdminBase(BaseModel):
    nom: str
    email: EmailStr
    role: RoleAdmin = RoleAdmin.moderateur

class AdminCreate(AdminBase):
    mot_de_passe: str

class AdminUpdate(BaseModel):
    nom: str | None = None
    email: EmailStr | None = None
    mot_de_passe: str | None = None
    role: RoleAdmin | None = None

class AdminOut(AdminBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class StatutUpdate(BaseModel):
    statut: StatutCompte