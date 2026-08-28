from typing import Union, Optional
from uuid import UUID
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from jose import JWTError
from app.models.admins import Admin
from app.core.database import get_db
from app.core.security import decode_token, is_account_locked
from app.crud.crud_utilisateur import crud_utilisateur
from app.crud.crud_entreprise import crud_entreprise
from app.crud.crud_admin import crud_admin
from app.models.utilisateurs import Utilisateur
from app.models.entreprises import Entreprise
from app.models.admins import Admin

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

# Type union pour l'utilisateur courant
CurrentUser = Union[Utilisateur, Entreprise, Admin]


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> CurrentUser:
    """
    Récupère l'utilisateur actuel (utilisateur, entreprise ou admin) à partir du JWT.
    Lève une 401 si le token est invalide ou si le compte est verrouillé/suspendu.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token invalide ou expiré",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_token(token)
        user_id: str = payload.get("sub")
        user_type: str = payload.get("type_compte")
        if not user_id or not user_type:
            raise credentials_exception
    except ValueError:
        raise credentials_exception

    # Récupération selon le type
    user = None
    if user_type == "utilisateur":
        user = await crud_utilisateur.get(db, id=UUID(user_id))
    elif user_type == "entreprise":
        user = await crud_entreprise.get(db, id=UUID(user_id))
    elif user_type == "admin":
        user = await crud_admin.get(db, id=UUID(user_id))
    else:
        raise credentials_exception

    if user is None:
        raise credentials_exception

    # Vérifier si le compte est verrouillé (tentatives échouées)
    if hasattr(user, "compte_verrouille_jusqu") and is_account_locked(user.compte_verrouille_jusqu):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Compte temporairement verrouillé. Réessayez plus tard.",
        )

    # Vérifier si le compte est actif
    if hasattr(user, "statut_compte") and user.statut_compte != "actif":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Compte {user.statut_compte}. Contactez le support.",
        )

    return user


# Dépendances spécialisées (pour restreindre à un type)
async def get_current_utilisateur(
    current_user: CurrentUser = Depends(get_current_user),
) -> Utilisateur:
    if not isinstance(current_user, Utilisateur):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cette route est réservée aux candidats.",
        )
    return current_user


async def get_current_entreprise(
    current_user: CurrentUser = Depends(get_current_user),
) -> Entreprise:
    if not isinstance(current_user, Entreprise):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cette route est réservée aux entreprises.",
        )
    return current_user


async def get_current_admin(
    current_user: CurrentUser = Depends(get_current_user),
) -> Admin:
    if not isinstance(current_user, Admin):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cette route est réservée aux administrateurs.",
        )
    return current_user

async def get_current_admin(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> Admin:
    """Vérifie que l'utilisateur est un admin."""
    try:
        payload = decode_token(token)
        user_id = payload.get("sub")
        user_type = payload.get("type_compte")
        if not user_id or user_type != "admin":
            raise HTTPException(401, "Accès administrateur requis")
        admin = await crud_admin.get(db, id=UUID(user_id))
        if not admin:
            raise HTTPException(401, "Admin non trouvé")
        return admin
    except Exception:
        raise HTTPException(401, "Token invalide ou expiré")

async def get_current_super_admin(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> Admin:
    """Vérifie que l'utilisateur est un super_admin."""
    admin = await get_current_admin(token, db)
    if admin.role != "super_admin":
        raise HTTPException(403, "Accès réservé aux super administrateurs")
    return admin