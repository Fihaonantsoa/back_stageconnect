from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from app.schemas.offre import OffreOut

class FavoriBase(BaseModel):
    utilisateur_id: UUID
    offre_id: UUID

class FavoriCreate(FavoriBase):
    pass

class FavoriUpdate(BaseModel):
    pass

class FavoriOut(FavoriBase):
    id: UUID
    offre: OffreOut | None = None 
    created_at: datetime

    class Config:
        from_attributes = True