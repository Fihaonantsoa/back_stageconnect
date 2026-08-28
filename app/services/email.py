import logging
from typing import Optional
from app.core.config import settings

logger = logging.getLogger(__name__)

async def send_email(
    to_email: str,
    subject: str,
    body: str,
    html_body: Optional[str] = None,
) -> bool:
    """
    Envoie un email (implémentation mockée pour le développement).
    En production, remplacez par FastAPI-Mail, SendGrid, SMTP, etc.
    """
    logger.info(f"📧 EMAIL envoyé à {to_email}")
    logger.info(f"   Sujet: {subject}")
    logger.info(f"   Corps: {body[:200]}...")
    return True


async def send_verification_email(to_email: str, token: str) -> bool:
    """Envoie l'email de vérification du compte."""
    verification_url = f"http://localhost:8000/api/v1/auth/verify-email?token={token}"
    subject = "Vérifiez votre email – Plateforme de stage"
    body = f"Bonjour,\n\nVeuillez vérifier votre email en cliquant sur le lien suivant :\n{verification_url}\n\nCordialement."
    html_body = f"""
    <h2>Bienvenue sur la Plateforme de stage</h2>
    <p>Pour activer votre compte, veuillez cliquer sur le lien ci-dessous :</p>
    <a href="{verification_url}">Vérifier mon email</a>
    <p>Si vous n'avez pas créé de compte, ignorez cet email.</p>
    """
    return await send_email(to_email, subject, body, html_body)


async def send_password_reset_email(to_email: str, token: str) -> bool:
    """Envoie l'email de réinitialisation du mot de passe."""
    reset_url = f"http://localhost:8000/api/v1/auth/reset-password?token={token}"
    subject = "Réinitialisation de votre mot de passe"
    body = f"Bonjour,\n\nCliquez sur le lien suivant pour réinitialiser votre mot de passe :\n{reset_url}\n\nCe lien expire dans 1 heure.\n\nCordialement."
    html_body = f"""
    <h2>Réinitialisation du mot de passe</h2>
    <p>Cliquez sur le bouton ci-dessous pour réinitialiser votre mot de passe :</p>
    <a href="{reset_url}">Réinitialiser</a>
    <p>Ce lien expire dans 1 heure.</p>
    """
    return await send_email(to_email, subject, body, html_body)