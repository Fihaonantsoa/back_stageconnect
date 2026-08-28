import uuid
from sqlalchemy import Column, String, Boolean, Text, ForeignKey, Enum as SQLEnum, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base
from app.core.enums import TypeCompte

class Message(Base):
    __tablename__ = "messages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    expediteur_id = Column(UUID(as_uuid=True), nullable=False)
    expediteur_type = Column(String(50), nullable=False) 
    destinataire_id = Column(UUID(as_uuid=True), nullable=False)
    destinataire_type = Column(String(50), nullable=False) 
    candidature_id = Column(UUID(as_uuid=True), ForeignKey("candidatures.id", ondelete="CASCADE"), nullable=True)
    contenu = Column(Text, nullable=False)
    lu = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    def __repr__(self):
        return f"<Message {self.id}>"