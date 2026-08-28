import uuid
from sqlalchemy import Column, String, Integer, DateTime, Enum as SQLEnum, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, foreign
from app.core.database import Base
from app.core.enums import RoleAdmin

class Admin(Base):
    __tablename__ = "admins"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nom = Column(String(100), nullable=False)
    email = Column(String, unique=True, nullable=False)
    mot_de_passe = Column(String(255), nullable=False)
    role = Column(SQLEnum(RoleAdmin, name="role_admin"), nullable=False, default=RoleAdmin.moderateur)

    token_reset = Column(String(255), nullable=True)
    token_reset_expire = Column(DateTime(timezone=True), nullable=True)
    tentatives_echouees = Column(Integer, nullable=False, default=0)
    derniere_tentative = Column(DateTime(timezone=True), nullable=True)
    compte_verrouille_jusqu = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relations (optionnel, si vous voulez que les admins aient des messages)
    messages_envoyes = relationship(
        "Message",
        primaryjoin="and_(foreign(Message.expediteur_id) == Admin.id, Message.expediteur_type == 'admin')",
        viewonly=True
    )
    messages_recus = relationship(
        "Message",
        primaryjoin="and_(foreign(Message.destinataire_id) == Admin.id, Message.destinataire_type == 'admin')",
        viewonly=True
    )
    notifications = relationship(
        "Notification",
        primaryjoin="and_(foreign(Notification.destinataire_id) == Admin.id, Notification.destinataire_type == 'admin')",
        viewonly=True
    )

    def __repr__(self):
        return f"<Admin {self.email}>"