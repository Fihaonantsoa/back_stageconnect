import uuid
from sqlalchemy import Column, String, Text, Integer, Date, Boolean, Numeric, ForeignKey, DateTime, Enum as SQLEnum, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.core.enums import TypeStage, StatutOffre

class OffreStage(Base):
    __tablename__ = "offres_stage"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entreprise_id = Column(UUID(as_uuid=True), ForeignKey("entreprises.id", ondelete="CASCADE"), nullable=False)
    titre = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    domaine = Column(String(150), nullable=True)
    type_stage = Column(SQLEnum(TypeStage, name="type_stage"), nullable=True)
    competences_requises = Column(Text, nullable=True)
    duree_mois = Column(Integer, nullable=True)
    date_debut = Column(Date, nullable=True)
    date_limite_candidature = Column(Date, nullable=True)
    lieu = Column(String(150), nullable=True)
    remunere = Column(Boolean, nullable=False, default=False)
    remuneration_montant = Column(Numeric(10, 2), nullable=True)
    nombre_postes = Column(Integer, nullable=False, default=1)
    statut = Column(SQLEnum(StatutOffre, name="statut_offre"), nullable=False, default=StatutOffre.brouillon)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    entreprise = relationship("Entreprise", back_populates="offres")
    candidatures = relationship("Candidature", back_populates="offre", cascade="all, delete-orphan")
    favoris = relationship("Favori", back_populates="offre", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<OffreStage {self.titre}>"