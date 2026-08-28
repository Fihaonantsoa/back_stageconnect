from sqlalchemy.ext.asyncio import AsyncSession
from app.models.notifications import Notification
from app.core.enums import StatutCandidature
from uuid import UUID
from typing import Optional

# ------------------------------------------------------------
# MAPPING STATUTS → LIBELLÉS
# ------------------------------------------------------------
STATUT_LABELS = {
    StatutCandidature.en_attente: "En attente",
    StatutCandidature.vue: "Vue",
    StatutCandidature.presele: "Présélectionné",
    StatutCandidature.entretien: "Entretien",
    StatutCandidature.acceptee: "Acceptée",
    StatutCandidature.refusee: "Refusée",
}

# ------------------------------------------------------------
# CRÉATION D'UNE NOTIFICATION
# ------------------------------------------------------------
async def create_notification(
    db: AsyncSession,
    destinataire_id: UUID,
    destinataire_type: str,
    type: str,
    contenu: str
) -> Notification:
    """
    Crée une notification pour un utilisateur.
    
    Args:
        db: Session SQLAlchemy asynchrone
        destinataire_id: UUID de l'utilisateur destinataire
        destinataire_type: "utilisateur" ou "entreprise" ou "admin"
        type: Type de notification (changement_statut, entretien, message, nouvelle_candidature)
        contenu: Message de la notification (déjà formaté)
    
    Returns:
        Notification: L'objet notification créé
    """
    notification = Notification(
        destinataire_id=destinataire_id,
        destinataire_type=destinataire_type,
        type=type,
        contenu=contenu
    )
    db.add(notification)
    await db.commit()
    await db.refresh(notification)
    return notification

# ------------------------------------------------------------
# GÉNÉRATEURS DE MESSAGES
# ------------------------------------------------------------
def format_status_change_message(
    offre_titre: str,
    ancien_statut: StatutCandidature,
    nouveau_statut: StatutCandidature
) -> str:
    """
    Génère un message de notification pour un changement de statut.
    
    Args:
        offre_titre: Titre de l'offre
        ancien_statut: Ancien statut (enum StatutCandidature)
        nouveau_statut: Nouveau statut (enum StatutCandidature)
    
    Returns:
        str: Message formaté avec des libellés lisibles
    """
    ancien_label = STATUT_LABELS.get(ancien_statut, ancien_statut)
    nouveau_label = STATUT_LABELS.get(nouveau_statut, nouveau_statut)
    return f"Votre candidature pour '{offre_titre}' a changé de statut : {ancien_label} -> {nouveau_label}"

def format_entretien_message(offre_titre: str, date_str: str) -> str:
    """
    Génère un message de notification pour la planification d'un entretien.
    
    Args:
        offre_titre: Titre de l'offre
        date_str: Date formatée de l'entretien (ex: "29/08/2026 à 09:02")
    
    Returns:
        str: Message formaté
    """
    return f"Un entretien a été planifié pour votre candidature à '{offre_titre}' le {date_str}"

def format_nouvelle_candidature_message(candidat_prenom: str, candidat_nom: str, offre_titre: str) -> str:
    """
    Génère un message pour une nouvelle candidature (côté entreprise).
    
    Args:
        candidat_prenom: Prénom du candidat
        candidat_nom: Nom du candidat
        offre_titre: Titre de l'offre
    
    Returns:
        str: Message formaté
    """
    return f"Nouvelle candidature de {candidat_prenom} {candidat_nom} pour l'offre '{offre_titre}'"