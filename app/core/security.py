"""Module de sécurité centralisé pour Xwétô.

Gère le hachage des mots de passe (bcrypt), la génération et la validation
des jetons JWT (access & refresh tokens) et les utilitaires pour les codes OTP.
"""
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import secrets
from typing import Any
import uuid

import bcrypt
import jwt

from app.core.config import settings
from app.core.exceptions import InvalidTokenError, TokenExpiredError

TOKEN_TYPE_ACCESS = "access"
TOKEN_TYPE_REFRESH = "refresh"


# ==============================================================================
# Hachage et vérification des mots de passe
# ==============================================================================

def get_password_hash(password: str) -> str:
    """Génère un hash bcrypt sécurisé pour un mot de passe en clair."""
    pwd_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(pwd_bytes, salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Vérifie si un mot de passe en clair correspond au hash stocké."""
    if not plain_password or not hashed_password:
        return False
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except (ValueError, TypeError):
        return False


# ==============================================================================
# Gestion des tokens JWT (Access & Refresh)
# ==============================================================================

def create_access_token(
    subject: str | uuid.UUID,
    extra_claims: dict[str, Any] | None = None,
    expires_delta: timedelta | None = None,
) -> str:
    """Génère un jeton JWT d'accès de courte durée (ex: 30 minutes)."""
    now = datetime.now(timezone.utc)
    if expires_delta:
        expire = now + expires_delta
    else:
        expire = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    payload: dict[str, Any] = {
        "sub": str(subject),
        "type": TOKEN_TYPE_ACCESS,
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
        "jti": str(uuid.uuid4()),
    }
    if extra_claims:
        payload.update(extra_claims)

    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_refresh_token(
    subject: str | uuid.UUID,
    extra_claims: dict[str, Any] | None = None,
    expires_delta: timedelta | None = None,
) -> str:
    """Génère un jeton JWT de rafraîchissement de longue durée (ex: 7 jours)."""
    now = datetime.now(timezone.utc)
    if expires_delta:
        expire = now + expires_delta
    else:
        expire = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

    payload: dict[str, Any] = {
        "sub": str(subject),
        "type": TOKEN_TYPE_REFRESH,
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
        "jti": str(uuid.uuid4()),
    }
    if extra_claims:
        payload.update(extra_claims)

    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_tokens_pair(
    subject: str | uuid.UUID,
    extra_claims: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Génère simultanément une paire (access_token, refresh_token)."""
    access_token = create_access_token(subject, extra_claims=extra_claims)
    refresh_token = create_refresh_token(subject, extra_claims=extra_claims)
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    }


def decode_token(token: str, expected_type: str | None = None) -> dict[str, Any]:
    """Décode et valide un jeton JWT.
    
    Vérifie l'expiration, l'algorithme, la signature et facultativement le type de token.
    Raises:
        TokenExpiredError: Si le token est expiré.
        InvalidTokenError: Si la signature ou la structure est invalide.
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
            options={"require": ["exp", "iat", "sub", "type"]},
        )
    except jwt.ExpiredSignatureError as exc:
        raise TokenExpiredError("Le jeton d'authentification a expiré") from exc
    except (jwt.InvalidTokenError, jwt.PyJWTError) as exc:
        raise InvalidTokenError("Jeton d'authentification invalide") from exc

    if expected_type and payload.get("type") != expected_type:
        raise InvalidTokenError(
            f"Type de jeton invalide : attendu '{expected_type}', reçu '{payload.get('type')}'"
        )

    return payload


# ==============================================================================
# Utilitaires pour codes OTP (SMS / Téléphone)
# ==============================================================================

def generate_numeric_otp(length: int = 6) -> str:
    """Génère un code OTP numérique aléatoire cryptographiquement sécurisé."""
    return "".join(secrets.choice("0123456789") for _ in range(length))


def hash_otp_code(code: str, identifier: str) -> str:
    """Hache un code OTP avec un sel cryptographique lié à l'identifiant et SECRET_KEY.
    
    Ne stocke JAMAIS le code OTP en clair dans la table `otp_codes`.
    """
    salt = f"{identifier}:{settings.SECRET_KEY}"
    return hmac.new(
        salt.encode("utf-8"),
        code.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def verify_otp_code(plain_code: str, identifier: str, stored_hash: str) -> bool:
    """Vérifie un code OTP en temps constant pour éviter les attaques temporelles."""
    expected_hash = hash_otp_code(plain_code, identifier)
    return hmac.compare_digest(expected_hash, stored_hash)
