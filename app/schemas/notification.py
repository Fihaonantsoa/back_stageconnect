from pydantic import BaseModel
from uuid import UUID
from datetime import datetime

class NotificationBase(BaseModel):
    destinataire_id: UUID
    destinataire_type: str
    type: str | None = None
    contenu: str

class NotificationCreate(NotificationBase):
    pass

class NotificationUpdate(BaseModel):
    lu: bool | None = None

class NotificationOut(NotificationBase):
    id: UUID
    lu: bool
    created_at: datetime

    class Config:
        from_attributes = True