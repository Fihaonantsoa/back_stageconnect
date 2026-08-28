import uuid
from sqlalchemy import Column, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base

class Favori(Base):
    __tablename__ = "favoris"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    utilisateur_id = Column(UUID(as_uuid=True), ForeignKey("utilisateurs.id", ondelete="CASCADE"), nullable=False)
    offre_id = Column(UUID(as_uuid=True), ForeignKey("offres_stage.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # La contrainte UNIQUE (utilisateur_id, offre_id) est dans la BDD, pas besoin de la mettre ici en Python

    # Relations
    utilisateur = relationship("Utilisateur", back_populates="favoris")
    offre = relationship("OffreStage", back_populates="favoris")

    def __repr__(self):
        return f"<Favori user={self.utilisateur_id} offre={self.offre_id}>"