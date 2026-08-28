import uuid
from sqlalchemy import Column, String, Text, ForeignKey, Enum as SQLEnum, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.core.enums import TypeEntretien, StatutEntretien

class Entretien(Base):
    __tablename__ = "entretiens"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    candidature_id = Column(UUID(as_uuid=True), ForeignKey("candidatures.id", ondelete="CASCADE"), nullable=False)
    date_entretien = Column(DateTime(timezone=True), nullable=False)
    lieu_ou_lien = Column(String(255), nullable=True)
    type_entretien = Column(SQLEnum(TypeEntretien, name="type_entretien"), nullable=True)
    statut = Column(SQLEnum(StatutEntretien, name="statut_entretien"), nullable=False, default=StatutEntretien.planifie)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relations
    candidature = relationship("Candidature", back_populates="entretiens")

    def __repr__(self):
        return f"<Entretien {self.id} - {self.statut}>"