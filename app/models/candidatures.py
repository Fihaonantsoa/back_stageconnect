import uuid
from sqlalchemy import Column, String, Text, ForeignKey, Enum as SQLEnum, func, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.core.enums import StatutCandidature

class Candidature(Base):
    __tablename__ = "candidatures"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    utilisateur_id = Column(UUID(as_uuid=True), ForeignKey("utilisateurs.id", ondelete="CASCADE"), nullable=False)
    offre_id = Column(UUID(as_uuid=True), ForeignKey("offres_stage.id", ondelete="CASCADE"), nullable=False)
    cv_id = Column(UUID(as_uuid=True), ForeignKey("cvs.id", ondelete="SET NULL"), nullable=True)
    lettre_motivation = Column(Text, nullable=True)
    statut = Column(SQLEnum(StatutCandidature, name="statut_candidature"), nullable=False, default=StatutCandidature.en_attente)
    note_interne = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relations
    utilisateur = relationship("Utilisateur", back_populates="candidatures")
    offre = relationship("OffreStage", back_populates="candidatures")
    cv = relationship("CV")
    entretiens = relationship("Entretien", back_populates="candidature", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Candidature {self.id} - {self.statut}>"