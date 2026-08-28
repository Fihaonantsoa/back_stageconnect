from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional
from app.core.enums import TypeCompte

class MessageBase(BaseModel):
    destinataire_id: UUID
    destinataire_type: TypeCompte
    contenu: str
    candidature_id: Optional[UUID] = None

class MessageCreate(MessageBase):
    pass

class MessageUpdate(BaseModel):
    lu: Optional[bool] = None

class MessageOut(MessageBase):
    id: UUID
    expediteur_id: UUID
    expediteur_type: TypeCompte
    lu: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Pour la réponse de liste des conversations
class ConversationOut(BaseModel):
    other_user: Optional[BaseModel]  # on peut utiliser un type Union plus précis
    other_type: TypeCompte
    candidature_id: Optional[UUID]
    last_message: MessageOut
    unread_count: int