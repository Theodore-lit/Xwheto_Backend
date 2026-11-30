"""Service métier gérant l'authentification, les inscriptions, les OTPs et les jetons JWT."""
from datetime import datetime, timedelta, timezone
import logging
import uuid

from app.core.config import settings
from app.core.exceptions import (
    DuplicateResourceError,
    InvalidCredentialsError,
    InvalidOtpError,
    InvalidTokenError,
    OtpAttemptsExceededError,
    PermissionDeniedError,
    UserNotFoundError,
)
from app.core.security import (
    TOKEN_TYPE_REFRESH,
    create_tokens_pair,
    decode_token,
    generate_numeric_otp,
    get_password_hash,
    hash_otp_code,
    verify_otp_code,
    verify_password,
)
from app.models.enums import OtpPurpose, UserStatus
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.requests.auth import (
    LoginRequest,
    RefreshTokenRequest,
    RegisterRequest,
    RequestOtpRequest,
    VerifyOtpRequest,
)

logger = logging.getLogger("xweto.services.auth")


class AuthService:
    """Orchestre la logique métier de l'authentification et des utilisateurs."""

    def __init__(self, user_repo: UserRepository) -> None:
        self.user_repo = user_repo

    async def register(self, req: RegisterRequest) -> tuple[User, dict[str, str]]:
        """Inscrit un nouvel utilisateur avec vérification d'unicité."""
        # 1. Vérifie si le téléphone ou l'email est déjà enregistré
        if req.phone:
            existing_phone = await self.user_repo.get_by_phone(req.phone)
            if existing_phone:
                raise DuplicateResourceError(
                    f"Le numéro de téléphone {req.phone} est déjà associé à un compte"
                )

        if req.email:
            existing_email = await self.user_repo.get_by_email(req.email)
            if existing_email:
                raise DuplicateResourceError(
                    f"L'adresse email {req.email} est déjà associée à un compte"
                )

        # 2. Hachage sécurisé du mot de passe
        hashed_pwd = get_password_hash(req.password)

        # 3. Création de l'entité User
        user = User(
            phone=req.phone,
            email=req.email.lower() if req.email else None,
            password_hash=hashed_pwd,
            full_name=req.full_name,
            preferred_language=req.preferred_language,
            status=UserStatus.ACTIF,
            profile_completed=False,
        )
        user = await self.user_repo.add(user)
        await self.user_repo.db.commit()

        # 4. Génération des jetons JWT
        tokens = create_tokens_pair(user.id)
        return user, tokens

    async def login(self, req: LoginRequest) -> tuple[User, dict[str, str]]:
        """Authentifie un utilisateur par identifiant (téléphone/email) et mot de passe."""
        user = await self.user_repo.get_by_identifier(req.identifier)
        if not user or not user.password_hash:
            raise InvalidCredentialsError()

        if not verify_password(req.password, user.password_hash):
            raise InvalidCredentialsError()

        if user.status != UserStatus.ACTIF:
            raise PermissionDeniedError("Votre compte est inactif ou suspendu")

        # Recharge avec les rôles contextuels
        user_with_roles = await self.user_repo.get_with_roles(user.id)
        active_user = user_with_roles or user

        tokens = create_tokens_pair(active_user.id)
        return active_user, tokens

    async def request_otp(self, req: RequestOtpRequest) -> tuple[str, int]:
        """Génère un code OTP et planifie son expédition sécurisée."""
        plain_code = generate_numeric_otp(6)
        code_hash = hash_otp_code(plain_code, req.identifier)
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)

        await self.user_repo.create_otp(
            identifier=req.identifier,
            purpose=req.purpose,
            code_hash=code_hash,
            expires_at=expires_at,
        )
        await self.user_repo.db.commit()

        # En développement ou test : on affiche le code dans les journaux
        logger.info(
            "🔑 [OTP DÉVELOPPEMENT] Code pour %s (%s) : %s",
            req.identifier,
            req.purpose.value,
            plain_code,
        )

        return "Un code de confirmation vous a été envoyé", 600

    async def verify_otp(self, req: VerifyOtpRequest) -> tuple[User, dict[str, str]]:
        """Valide un code OTP et connecte automatiquement l'utilisateur."""
        otp = await self.user_repo.get_active_otp(req.identifier, req.purpose)
        if not otp:
            raise InvalidOtpError("Code OTP expiré ou introuvable. Veuillez en demander un nouveau.")

        if otp.attempts >= 5:
            raise OtpAttemptsExceededError()

        is_valid = verify_otp_code(req.code, req.identifier, otp.code_hash)
        if not is_valid:
            await self.user_repo.increment_otp_attempts(otp)
            await self.user_repo.db.commit()
            raise InvalidOtpError("Code de vérification incorrect")

        # Marque le code comme consommé
        await self.user_repo.consume_otp(otp)

        # Recherche ou provisionne l'utilisateur lié à l'identifiant
        user = await self.user_repo.get_by_identifier(req.identifier)
        now = datetime.now(timezone.utc)

        if not user:
            # Provisioning automatique si premier login par OTP
            is_email = "@" in req.identifier
            user = User(
                phone=req.identifier if not is_email else None,
                email=req.identifier.lower() if is_email else None,
                full_name="Utilisateur Xwétô",
                status=UserStatus.ACTIF,
                phone_verified_at=now if not is_email else None,
                email_verified_at=now if is_email else None,
            )
            user = await self.user_repo.add(user)
        else:
            # Met à jour les vérifications
            if "@" in req.identifier:
                user.email_verified_at = now
            else:
                user.phone_verified_at = now

        await self.user_repo.db.commit()

        user_with_roles = await self.user_repo.get_with_roles(user.id)
        active_user = user_with_roles or user

        tokens = create_tokens_pair(active_user.id)
        return active_user, tokens

    async def refresh_tokens(self, req: RefreshTokenRequest) -> dict[str, str]:
        """Renouvelle la paire de jetons d'accès via le jeton de rafraîchissement."""
        payload = decode_token(req.refresh_token, expected_type=TOKEN_TYPE_REFRESH)
        user_id_str = payload.get("sub")
        if not user_id_str:
            raise InvalidTokenError("Jeton de rafraîchissement invalide")

        user_id = uuid.UUID(user_id_str)
        user = await self.user_repo.get_by_id(user_id)
        if not user or user.status != UserStatus.ACTIF:
            raise PermissionDeniedError("Compte utilisateur inactif ou introuvable")

        return create_tokens_pair(user.id)

    async def get_me(self, user_id: uuid.UUID) -> User:
        """Récupère le profil complet de l'utilisateur connecté avec ses rôles contextuels."""
        user = await self.user_repo.get_with_roles(user_id)
        if not user:
            raise UserNotFoundError("Utilisateur introuvable")
        return user
