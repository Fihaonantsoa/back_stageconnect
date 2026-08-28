from pydantic import BaseModel
from uuid import UUID
from datetime import datetime

class CVBase(BaseModel):
    titre: str | None = None
    fichier_path: str
    est_principal: bool = False

class CVCreate(CVBase):
    pass

class CVUpdate(BaseModel):
    titre: str | None = None
    fichier_path: str | None = None
    est_principal: bool | None = None

class CVOut(CVBase):
    id: UUID
    utilisateur_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True