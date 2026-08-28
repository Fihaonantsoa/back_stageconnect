import uuid
from sqlalchemy import Column, String, Date, Text, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base

class Experience(Base):
    __tablename__ = "experiences"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    utilisateur_id = Column(UUID(as_uuid=True), ForeignKey("utilisateurs.id", ondelete="CASCADE"), nullable=False)
    entreprise_nom = Column(String(150), nullable=True)
    poste = Column(String(150), nullable=True)
    date_debut = Column(Date, nullable=True)
    date_fin = Column(Date, nullable=True)
    description = Column(Text, nullable=True)

    # Relation
    utilisateur = relationship("Utilisateur", back_populates="experiences")

    def __repr__(self):
        return f"<Experience {self.poste} - {self.entreprise_nom}>"