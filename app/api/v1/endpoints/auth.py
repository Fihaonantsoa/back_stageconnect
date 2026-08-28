from datetime import datetime, timedelta, timezone
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_verification_token,
    is_account_locked,
)

from app.core.enums import StatutCompte
from app.core.exceptions import AppException
from app.schemas.auth import LoginRequest, TokenResponse, RefreshRequest
from app.schemas.utilisateur import UtilisateurCreate, UtilisateurOut
from app.schemas.entreprise import EntrepriseCreate, EntrepriseOut
from app.crud.crud_utilisateur import crud_utilisateur
from app.crud.crud_entreprise import crud_entreprise
from app.crud.crud_admin import crud_admin
from app.services.email import send_verification_email, send_password_reset_email

router = APIRouter()

# --- Configuration de verrouillage ---
MAX_LOGIN_ATTEMPTS = 5
LOCK_DURATION_MINUTES = 15

STATUT_LABELS = {
    StatutCompte.suspendu: "suspendu",
    StatutCompte.supprime: "supprimé",
    StatutCompte.actif: "actif",  # non utilisé ici
}

async def _lock_account(db_obj, db: AsyncSession):
    """Verrouille un compte après trop de tentatives."""
    db_obj.compte_verrouille_jusqu = datetime.now(timezone.utc) + timedelta(minutes=LOCK_DURATION_MINUTES)
    db.add(db_obj)
    await db.commit()

@router.post("/register/utilisateur", response_model=UtilisateurOut, status_code=201)
async def register_utilisateur(
    data: UtilisateurCreate,
    db: AsyncSession = Depends(get_db),
):
    """Inscription d'un nouveau candidat."""
    # Vérifier si l'email existe déjà
    existing = await crud_utilisateur.get_by_email(db, data.email)
    if existing:
        raise HTTPException(status_code=400, detail="Un compte avec cet email existe déjà.")

    # Hachage du mot de passe
    hashed = hash_password(data.mot_de_passe)
    user_data = data.dict(exclude={"mot_de_passe"})
    user_data["mot_de_passe"] = hashed

    # Générer token de vérification
    verification_token = generate_verification_token()
    user_data["token_verification_email"] = verification_token
    # On crée l'utilisateur
    new_user = await crud_utilisateur.create(db, obj_in=UtilisateurCreate(**user_data))

    # Envoyer l'email de vérification (en arrière-plan idéalement, mais on le fait synchrone pour l'instant)
    await send_verification_email(new_user.email, verification_token)

    return new_user


@router.post("/register/entreprise", response_model=EntrepriseOut, status_code=201)
async def register_entreprise(
    data: EntrepriseCreate,
    db: AsyncSession = Depends(get_db),
):
    """Inscription d'une nouvelle entreprise (nécessite validation admin pour être 'verifiee')."""
    existing = await crud_entreprise.get_by_email(db, data.email)
    if existing:
        raise HTTPException(status_code=400, detail="Un compte avec cet email existe déjà.")

    hashed = hash_password(data.mot_de_passe)
    ent_data = data.dict(exclude={"mot_de_passe"})
    ent_data["mot_de_passe"] = hashed
    verification_token = generate_verification_token()
    ent_data["token_verification_email"] = verification_token

    new_ent = await crud_entreprise.create(db, obj_in=EntrepriseCreate(**ent_data))
    await send_verification_email(new_ent.email, verification_token)
    return new_ent


@router.post("/login", response_model=TokenResponse)
async def login(
    data: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    # 1. Trouver l'utilisateur selon le type
    user = None
    user_type = data.type_compte
    if user_type == "utilisateur":
        user = await crud_utilisateur.get_by_email(db, data.email)
    elif user_type == "entreprise":
        user = await crud_entreprise.get_by_email(db, data.email)
    elif user_type == "admin":
        user = await crud_admin.get_by_email(db, data.email)
    else:
        raise HTTPException(status_code=400, detail="Type de compte invalide.")

    if not user:
        raise HTTPException(status_code=401, detail="Email ou mot de passe incorrect.")

    # 2. Vérifier si le compte est verrouillé (tentatives échouées)
    if is_account_locked(user.compte_verrouille_jusqu):
        raise HTTPException(
            status_code=403,
            detail=f"Compte verrouillé jusqu'au {user.compte_verrouille_jusqu.strftime('%H:%M')}. Réessayez plus tard.",
        )

    # 3. Vérifier le mot de passe
    if not verify_password(data.mot_de_passe, user.mot_de_passe):
        # Incrémenter les tentatives échouées
        user.tentatives_echouees += 1
        user.derniere_tentative = datetime.now(timezone.utc)

        if user.tentatives_echouees >= MAX_LOGIN_ATTEMPTS:
            await _lock_account(user, db)
            await db.refresh(user)
            raise HTTPException(
                status_code=403,
                detail=f"Trop de tentatives. Compte verrouillé jusqu'au {user.compte_verrouille_jusqu.strftime('%H:%M')}.",
            )

        await db.commit()
        raise HTTPException(status_code=401, detail="Email ou mot de passe incorrect.")

    # 4. ✅ Vérifier le statut du compte (actif, suspendu, supprimé), Les admins n'ont pas de statut_compte, on ignore la vérification pour eux
    if hasattr(user, 'statut_compte') and user.statut_compte != StatutCompte.actif:
        label = STATUT_LABELS.get(user.statut_compte, user.statut_compte)
        raise HTTPException(
            status_code=403,
            detail=f"Votre compte est {label}. Veuillez contacter le support."
        )

    # 5. Succès : Réinitialiser les tentatives
    user.tentatives_echouees = 0
    user.derniere_tentative = None
    user.compte_verrouille_jusqu = None
    await db.commit()

    # 6. Générer les tokens
    token_data = {"sub": str(user.id), "type_compte": user_type}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@router.post("/refresh", response_model=TokenResponse)
async def refresh_access_token(
    data: RefreshRequest,
):
    """
    Rafraîchit l'access_token à l'aide du refresh_token.
    """
    try:
        payload = decode_token(data.refresh_token)
        # Vérifier que c'est bien un refresh token
        if payload.get("type") != "refresh":
            raise ValueError("Token n'est pas un refresh token")

        user_id = payload.get("sub")
        user_type = payload.get("type_compte")
        if not user_id or not user_type:
            raise ValueError("Payload invalide")

        # Générer un nouvel access token
        new_access = create_access_token({"sub": user_id, "type_compte": user_type})

        # On pourrait aussi émettre un nouveau refresh token pour plus de sécurité (rotation)
        # Mais on garde le même pour simplifier
        return TokenResponse(
            access_token=new_access,
            refresh_token=data.refresh_token,  # On réutilise le même
        )
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Refresh token invalide: {str(e)}")


@router.post("/verify-email")
async def verify_email(
    token: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """
    Vérifie l'email du candidat ou de l'entreprise avec le token reçu par email.
    """
    # Chercher dans les deux tables (lourd, mais acceptable en début de projet)
    user = await crud_utilisateur.get_by_email(db, token)  # impossible
    # Mieux : chercher par token directement
    # On va faire une requête directe pour l'exemple.
    from sqlalchemy import select
    from app.models.utilisateurs import Utilisateur
    from app.models.entreprises import Entreprise

    # Chercher utilisateur
    result = await db.execute(
        select(Utilisateur).where(Utilisateur.token_verification_email == token)
    )
    user = result.scalar_one_or_none()

    if user:
        user.email_verifie = True
        user.token_verification_email = None
        await db.commit()
        return {"message": "Email vérifié avec succès. Vous pouvez maintenant vous connecter."}

    # Chercher entreprise
    result = await db.execute(
        select(Entreprise).where(Entreprise.token_verification_email == token)
    )
    ent = result.scalar_one_or_none()
    if ent:
        ent.email_verifie = True
        ent.token_verification_email = None
        await db.commit()
        return {"message": "Email vérifié avec succès. Vous pouvez maintenant vous connecter."}

    raise HTTPException(status_code=400, detail="Token de vérification invalide ou expiré.")


@router.post("/forgot-password")
async def forgot_password(
    email: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Envoie un email de réinitialisation du mot de passe.
    """
    # Chercher dans les 3 tables
    from sqlalchemy import select
    from app.models.utilisateurs import Utilisateur
    from app.models.entreprises import Entreprise
    from app.models.admins import Admin

    # Cette recherche est simplifiée, on pourrait faire une union mais on va itérer.
    tables = [
        (Utilisateur, crud_utilisateur),
        (Entreprise, crud_entreprise),
        (Admin, crud_admin),
    ]
    user_obj = None
    for model, crud in tables:
        user_obj = await crud.get_by_email(db, email)
        if user_obj:
            break

    if not user_obj:
        # Pour des raisons de sécurité, on ne dit pas si l'email existe
        return {"message": "Si l'email existe, un lien de réinitialisation a été envoyé."}

    # Générer un token de reset et l'enregistrer
    reset_token = generate_verification_token()
    user_obj.token_reset = reset_token
    user_obj.token_reset_expire = datetime.now(timezone.utc) + timedelta(hours=1)
    await db.commit()

    await send_password_reset_email(email, reset_token)
    return {"message": "Si l'email existe, un lien de réinitialisation a été envoyé."}


@router.post("/reset-password")
async def reset_password(
    token: str = Query(...),
    new_password: str = Query(..., min_length=8),
    db: AsyncSession = Depends(get_db),
):
    """
    Réinitialise le mot de passe à l'aide du token reçu par email.
    """
    from sqlalchemy import select
    from app.models.utilisateurs import Utilisateur
    from app.models.entreprises import Entreprise
    from app.models.admins import Admin

    now = datetime.now(timezone.utc)
    tables = [Utilisateur, Entreprise, Admin]
    user_obj = None
    for model in tables:
        result = await db.execute(
            select(model).where(
                model.token_reset == token,
                model.token_reset_expire > now,
            )
        )
        user_obj = result.scalar_one_or_none()
        if user_obj:
            break

    if not user_obj:
        raise HTTPException(status_code=400, detail="Token invalide ou expiré.")

    # Mettre à jour le mot de passe
    user_obj.mot_de_passe = hash_password(new_password)
    user_obj.token_reset = None
    user_obj.token_reset_expire = None
    await db.commit()

    return {"message": "Mot de passe réinitialisé avec succès."}