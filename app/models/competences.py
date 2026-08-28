import uuid
from sqlalchemy import Column, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base

class Competence(Base):
    __tablename__ = "competences"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nom = Column(String(100), unique=True, nullable=False)

    utilisateur_competences = relationship("UtilisateurCompetence", back_populates="competence", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Competence {self.nom}>"