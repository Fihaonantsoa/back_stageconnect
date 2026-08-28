from uuid import UUID
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.deps import get_current_user, get_db
from app.models.notifications import Notification
from app.schemas.notification import NotificationOut

router = APIRouter()

@router.get("/me", response_model=List[NotificationOut])
async def get_my_notifications(
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    non_lues_seulement: bool = False,
    skip: int = 0,
    limit: int = 100,
):
    """
    Liste les notifications de l'utilisateur connecté.
    """
    # Déterminer le type de l'utilisateur
    if hasattr(current_user, 'prenom'):
        user_type = "utilisateur"
    elif hasattr(current_user, 'nom_entreprise'):
        user_type = "entreprise"
    else:
        user_type = "admin"
    
    query = select(Notification).where(
        Notification.destinataire_id == current_user.id,
        Notification.destinataire_type == user_type
    )
    
    if non_lues_seulement:
        query = query.where(Notification.lu == False)
    
    query = query.order_by(Notification.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()

@router.patch("/{notification_id}/read", status_code=200)
async def mark_notification_as_read(
    notification_id: UUID,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Marque une notification comme lue.
    """
    notification = await db.get(Notification, notification_id)
    if not notification:
        raise HTTPException(404, "Notification non trouvée")
    
    # Déterminer le type de l'utilisateur
    if hasattr(current_user, 'prenom'):
        user_type = "utilisateur"
    elif hasattr(current_user, 'nom_entreprise'):
        user_type = "entreprise"
    else:
        user_type = "admin"
    
    # Vérifier que le destinataire est bien l'utilisateur courant
    if notification.destinataire_id != current_user.id or notification.destinataire_type != user_type:
        raise HTTPException(403, "Vous n'êtes pas le destinataire de cette notification")
    
    notification.lu = True
    await db.commit()
    return {"message": "Notification marquée comme lue"}

@router.get("/non-lues", response_model=int)
async def get_unread_notifications_count(
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Retourne le nombre de notifications non lues.
    """
    # Déterminer le type de l'utilisateur
    if hasattr(current_user, 'prenom'):
        user_type = "utilisateur"
    elif hasattr(current_user, 'nom_entreprise'):
        user_type = "entreprise"
    else:
        user_type = "admin"
    
    result = await db.execute(
        select(Notification)
        .where(
            Notification.destinataire_id == current_user.id,
            Notification.destinataire_type == user_type,
            Notification.lu == False
        )
    )
    notifications = result.scalars().all()
    return len(notifications)

@router.post("/mark-all-read", status_code=200)
async def mark_all_notifications_as_read(
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Marque toutes les notifications comme lues.
    """
    # Déterminer le type de l'utilisateur
    if hasattr(current_user, 'prenom'):
        user_type = "utilisateur"
    elif hasattr(current_user, 'nom_entreprise'):
        user_type = "entreprise"
    else:
        user_type = "admin"
    
    result = await db.execute(
        select(Notification).where(
            Notification.destinataire_id == current_user.id,
            Notification.destinataire_type == user_type,
            Notification.lu == False
        )
    )
    notifications = result.scalars().all()
    
    for notif in notifications:
        notif.lu = True
    
    await db.commit()
    return {"message": f"{len(notifications)} notifications marquées comme lues"}