import uuid
from sqlalchemy import Column, String, Boolean, Date, DateTime, Integer, Text, Enum as SQLEnum, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, foreign
from app.core.database import Base
from app.core.enums import StatutCompte

class Utilisateur(Base):
    __tablename__ = "utilisateurs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nom = Column(String(100), nullable=False)
    prenom = Column(String(100), nullable=False)
    email = Column(String, unique=True, nullable=False)
    mot_de_passe = Column(String(255), nullable=False)
    telephone = Column(String(20), nullable=True)
    date_naissance = Column(Date, nullable=True)
    adresse = Column(String(255), nullable=True)
    ville = Column(String(100), nullable=True)
    niveau_etude = Column(String(100), nullable=True)
    etablissement = Column(String(150), nullable=True)
    domaine_recherche = Column(String(150), nullable=True)
    photo_profil = Column(String(255), nullable=True)
    bio = Column(Text, nullable=True)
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

    # Relations
    cvs = relationship("CV", back_populates="utilisateur", cascade="all, delete-orphan")
    formations = relationship("Formation", back_populates="utilisateur", cascade="all, delete-orphan")
    experiences = relationship("Experience", back_populates="utilisateur", cascade="all, delete-orphan")
    utilisateur_competences = relationship("UtilisateurCompetence", back_populates="utilisateur", cascade="all, delete-orphan")
    favoris = relationship("Favori", back_populates="utilisateur", cascade="all, delete-orphan")
    candidatures = relationship("Candidature", back_populates="utilisateur", cascade="all, delete-orphan")

    # Messages (polymorphes) – avec foreign() pour indiquer la clé étrangère
    messages_envoyes = relationship(
        "Message",
        primaryjoin="and_(foreign(Message.expediteur_id) == Utilisateur.id, Message.expediteur_type == 'utilisateur')",
        viewonly=True
    )
    messages_recus = relationship(
        "Message",
        primaryjoin="and_(foreign(Message.destinataire_id) == Utilisateur.id, Message.destinataire_type == 'utilisateur')",
        viewonly=True
    )
    notifications = relationship(
        "Notification",
        primaryjoin="and_(foreign(Notification.destinataire_id) == Utilisateur.id, Notification.destinataire_type == 'utilisateur')",
        viewonly=True
    )

    def __repr__(self):
        return f"<Utilisateur {self.email}>"