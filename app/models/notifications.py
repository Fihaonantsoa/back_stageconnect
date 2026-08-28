import uuid
from sqlalchemy import Column, String, Boolean, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    destinataire_id = Column(UUID(as_uuid=True), nullable=False)
    destinataire_type = Column(String(50), nullable=False)  # String simple, pas Enum
    type = Column(String(50), nullable=True)
    contenu = Column(String(255), nullable=False)
    lu = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    def __repr__(self):
        return f"<Notification {self.id}>"