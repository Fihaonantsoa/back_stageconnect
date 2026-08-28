import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import settings

# Contexte de hachage : utilise argon2 en priorité, bcrypt en fallback
pwd_context = CryptContext(
    schemes=["argon2", "bcrypt"],
    deprecated="auto",
    bcrypt__truncate_error=False,  # évite l'erreur si le mot de passe dépasse 72 octets
)

def _truncate_password(password: str) -> str:
    """Tronque le mot de passe à 72 caractères (bcrypt limite)."""
    return password[:72]

def hash_password(password: str) -> str:
    """
    Hache un mot de passe.
    Si bcrypt est utilisé, on tronque automatiquement à 72 caractères.
    """
    return pwd_context.hash(_truncate_password(password))

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Vérifie un mot de passe en clair contre un hash.
    On tronque avant vérification pour coïncider avec le hachage.
    """
    return pwd_context.verify(_truncate_password(plain_password), hashed_password)

# ---- JWT ----
def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def create_refresh_token(data: Dict[str, Any]) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def decode_token(token: str) -> Dict[str, Any]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError as e:
        raise ValueError(f"Token invalide ou expiré: {str(e)}")

def generate_verification_token() -> str:
    return secrets.token_urlsafe(32)

def is_account_locked(compte_verrouille_jusqu: Optional[datetime]) -> bool:
    if compte_verrouille_jusqu is None:
        return False
    return compte_verrouille_jusqu > datetime.now(timezone.utc)