import uuid
from sqlalchemy import Column, ForeignKey, Enum as SQLEnum, PrimaryKeyConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.core.enums import NiveauCompetence

class UtilisateurCompetence(Base):
    __tablename__ = "utilisateur_competences"

    utilisateur_id = Column(UUID(as_uuid=True), ForeignKey("utilisateurs.id", ondelete="CASCADE"), nullable=False)
    competence_id = Column(UUID(as_uuid=True), ForeignKey("competences.id", ondelete="CASCADE"), nullable=False)
    niveau = Column(SQLEnum(NiveauCompetence, name="niveau_competence"), nullable=True)

    __table_args__ = (
        PrimaryKeyConstraint('utilisateur_id', 'competence_id'),
    )

    utilisateur = relationship("Utilisateur", back_populates="utilisateur_competences")
    competence = relationship("Competence", back_populates="utilisateur_competences")

    def __repr__(self):
        return f"<UtilisateurCompetence user={self.utilisateur_id} comp={self.competence_id}>"