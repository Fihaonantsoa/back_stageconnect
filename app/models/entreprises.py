import uuid
from sqlalchemy import Column, String, Boolean, DateTime, Integer, Text, Enum as SQLEnum, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, foreign
from app.core.database import Base
from app.core.enums import StatutCompte, TailleEntreprise

class Entreprise(Base):
    __tablename__ = "entreprises"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nom_entreprise = Column(String(150), nullable=False)
    email = Column(String, unique=True, nullable=False)
    mot_de_passe = Column(String(255), nullable=False)
    secteur_activite = Column(String(150), nullable=True)
    taille_entreprise = Column(SQLEnum(TailleEntreprise, name="taille_entreprise"), nullable=True)
    adresse = Column(String(255), nullable=True)
    ville = Column(String(100), nullable=True)
    telephone = Column(String(20), nullable=True)
    site_web = Column(String(255), nullable=True)
    logo = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    verifiee = Column(Boolean, nullable=False, default=False)
    statut_compte = Column(SQLEnum(StatutCompte, name="statut_compte"), nullable=False, default=StatutCompte.actif)

    email_verifie = Column(Boolean, nullable=False, default=False)
    token_verification_email = Column(String(255), nullable=True)

    token_reset = Column(String(255), nullable=True)
    token_reset_expire = Column(DateTime(timezone=True), nullable=True)
    tentatives_echouees = Column(Integer, nullable=False, default=0)
    derniere_tentative = Column(DateTime(timezone=True), nullable=True)
    compte_verrouille_jusqu = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    offres = relationship("OffreStage", back_populates="entreprise", cascade="all, delete-orphan")

    messages_envoyes = relationship(
        "Message",
        primaryjoin="and_(foreign(Message.expediteur_id) == Entreprise.id, Message.expediteur_type == 'entreprise')",
        viewonly=True
    )
    messages_recus = relationship(
        "Message",
        primaryjoin="and_(foreign(Message.destinataire_id) == Entreprise.id, Message.destinataire_type == 'entreprise')",
        viewonly=True
    )
    notifications = relationship(
        "Notification",
        primaryjoin="and_(foreign(Notification.destinataire_id) == Entreprise.id, Notification.destinataire_type == 'entreprise')",
        viewonly=True
    )

    def __repr__(self):
        return f"<Entreprise {self.nom_entreprise}>"