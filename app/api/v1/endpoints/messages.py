from uuid import UUID
from typing import List, Optional, Union
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, desc, func
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user, get_db
from app.models.messages import Message
from app.models.utilisateurs import Utilisateur
from app.models.entreprises import Entreprise
from app.models.admins import Admin
from app.models.candidatures import Candidature
from app.schemas.message import MessageCreate, MessageOut, ConversationOut
from app.services.notification_service import create_notification

router = APIRouter()

@router.post("/send", response_model=MessageOut, status_code=201)
async def send_message(
    data: MessageCreate,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Envoie un message à un destinataire."""
    # Déterminer le type du compte courant
    if hasattr(current_user, 'prenom'):
        user_type = "utilisateur"
    elif hasattr(current_user, 'nom_entreprise'):
        user_type = "entreprise"
    else:
        user_type = "admin"

    # Vérifier que le destinataire existe (optionnel)
    # On peut aussi vérifier que la candidature existe si fournie

    message = Message(
        expediteur_id=current_user.id,
        expediteur_type=user_type,
        destinataire_id=data.destinataire_id,
        destinataire_type=data.destinataire_type,
        contenu=data.contenu,
        candidature_id=data.candidature_id
    )
    db.add(message)
    await db.commit()
    await db.refresh(message)

    # Notifier le destinataire (via notification)
    await create_notification(
        db=db,
        destinataire_id=data.destinataire_id,
        destinataire_type=data.destinataire_type,
        type="message",
        contenu=f"Nouveau message de {current_user.nom if hasattr(current_user, 'nom') else current_user.nom_entreprise}"
    )

    return message


@router.get("/recus", response_model=List[MessageOut])
async def get_received_messages(
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
):
    """Liste les messages reçus par l'utilisateur connecté."""
    user_type = get_user_type(current_user)
    result = await db.execute(
        select(Message)
        .where(
            Message.destinataire_id == current_user.id,
            Message.destinataire_type == user_type
        )
        .order_by(desc(Message.created_at))
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


@router.get("/envoyes", response_model=List[MessageOut])
async def get_sent_messages(
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
):
    """Liste les messages envoyés par l'utilisateur connecté."""
    user_type = get_user_type(current_user)
    result = await db.execute(
        select(Message)
        .where(
            Message.expediteur_id == current_user.id,
            Message.expediteur_type == user_type
        )
        .order_by(desc(Message.created_at))
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


@router.patch("/{message_id}/read", status_code=200)
async def mark_message_as_read(
    message_id: UUID,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Marque un message comme lu."""
    message = await db.get(Message, message_id)
    if not message:
        raise HTTPException(404, "Message non trouvé")

    user_type = get_user_type(current_user)
    if message.destinataire_id != current_user.id or message.destinataire_type != user_type:
        raise HTTPException(403, "Vous n'êtes pas le destinataire de ce message")

    message.lu = True
    await db.commit()
    return {"message": "Message marqué comme lu"}


@router.get("/non-lus", response_model=int)
async def get_unread_count(
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retourne le nombre de messages non lus."""
    user_type = get_user_type(current_user)
    result = await db.execute(
        select(func.count())
        .select_from(Message)
        .where(
            Message.destinataire_id == current_user.id,
            Message.destinataire_type == user_type,
            Message.lu == False
        )
    )
    return result.scalar() or 0


@router.get("/conversations", response_model=List[ConversationOut])
async def get_conversations(
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Liste les conversations de l'utilisateur connecté.
    Regroupe les messages par autre participant (et éventuellement par candidature).
    """
    user_type = get_user_type(current_user)

    # Récupérer tous les messages envoyés ou reçus
    messages_query = select(Message).where(
        or_(
            and_(Message.expediteur_id == current_user.id, Message.expediteur_type == user_type),
            and_(Message.destinataire_id == current_user.id, Message.destinataire_type == user_type)
        )
    ).order_by(desc(Message.created_at))

    messages = (await db.execute(messages_query)).scalars().all()

    # Construire la liste des conversations
    conversations_dict = {}
    for msg in messages:
        if msg.expediteur_id == current_user.id and msg.expediteur_type == user_type:
            other_id = msg.destinataire_id
            other_type = msg.destinataire_type
        else:
            other_id = msg.expediteur_id
            other_type = msg.expediteur_type

        key = (other_id, other_type, msg.candidature_id)
        if key not in conversations_dict:
            conversations_dict[key] = {
                "other_id": other_id,
                "other_type": other_type,
                "candidature_id": msg.candidature_id,
                "last_message": msg,
                "unread_count": 0,
            }
        # Compter les non-lus (si le message est pour current_user)
        if msg.destinataire_id == current_user.id and msg.destinataire_type == user_type and not msg.lu:
            conversations_dict[key]["unread_count"] += 1

    # Convertir en liste et trier par date du dernier message
    conversations = sorted(
        conversations_dict.values(),
        key=lambda x: x["last_message"].created_at,
        reverse=True
    )

    # Charger les informations de l'autre utilisateur
    result = []
    for conv in conversations:
        other_user = None
        if conv["other_type"] == "utilisateur":
            other_user = await db.get(Utilisateur, conv["other_id"])
        elif conv["other_type"] == "entreprise":
            other_user = await db.get(Entreprise, conv["other_id"])
        elif conv["other_type"] == "admin":
            other_user = await db.get(Admin, conv["other_id"])

        result.append({
            "other_user": other_user,
            "other_type": conv["other_type"],
            "candidature_id": conv["candidature_id"],
            "last_message": conv["last_message"],
            "unread_count": conv["unread_count"],
        })

    return result


@router.get("/conversations/{other_user_id}")
async def get_conversation_messages(
    other_user_id: UUID,
    candidature_id: Optional[UUID] = None,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 50,
):
    """
    Récupère les messages d'une conversation avec un autre utilisateur.
    Optionnellement filtré par candidature.
    """
    user_type = get_user_type(current_user)
    other_type = None  # on peut le déduire du contexte, mais on peut aussi le passer en paramètre

    # Déterminer le type de l'autre utilisateur (pour simplifier, on le cherche)
    # Comme on a other_user_id, on peut le chercher dans chaque table
    other_user = await db.get(Utilisateur, other_user_id)
    if other_user:
        other_type = "utilisateur"
    else:
        other_user = await db.get(Entreprise, other_user_id)
        if other_user:
            other_type = "entreprise"
        else:
            other_user = await db.get(Admin, other_user_id)
            if other_user:
                other_type = "admin"
            else:
                raise HTTPException(404, "Utilisateur non trouvé")

    # Construire la requête
    query = select(Message).where(
        or_(
            and_(
                Message.expediteur_id == current_user.id,
                Message.expediteur_type == user_type,
                Message.destinataire_id == other_user_id,
                Message.destinataire_type == other_type
            ),
            and_(
                Message.destinataire_id == current_user.id,
                Message.destinataire_type == user_type,
                Message.expediteur_id == other_user_id,
                Message.expediteur_type == other_type
            )
        )
    )
    if candidature_id:
        query = query.where(Message.candidature_id == candidature_id)

    query = query.order_by(Message.created_at.asc()).offset(skip).limit(limit)
    messages = (await db.execute(query)).scalars().all()

    # Marquer les messages reçus comme lus
    for msg in messages:
        if msg.destinataire_id == current_user.id and msg.destinataire_type == user_type and not msg.lu:
            msg.lu = True
    await db.commit()

    return messages


# Helper
def get_user_type(user):
    if hasattr(user, 'prenom'):
        return "utilisateur"
    elif hasattr(user, 'nom_entreprise'):
        return "entreprise"
    else:
        return "admin"