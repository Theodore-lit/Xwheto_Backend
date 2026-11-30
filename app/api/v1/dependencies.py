"""Dépendances FastAPI injectables dans les routes de l'API v1."""
from typing import AsyncGenerator, Callable
import uuid

from fastapi import Depends, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import AuthenticationError, InvalidTokenError, PermissionDeniedError
from app.core.security import TOKEN_TYPE_ACCESS, decode_token
from app.models.enums import AdminRoleType, EntityType, RoleStatus, RoleType, UserStatus
from app.models.user import User
from app.repositories.admin_repository import AdminRepository
from app.repositories.ai_repository import AiRepository
from app.repositories.cleaning_repository import CleaningRepository
from app.repositories.communication_repository import CommunicationRepository
from app.repositories.contribution_repository import ContributionRepository
from app.repositories.house_repository import HouseRepository
from app.repositories.lease_repository import LeaseRepository
from app.repositories.legal_settings_repository import LegalAndSettingsRepository
from app.repositories.meter_reading_repository import MeterReadingRepository
from app.repositories.payment_repository import PaymentRepository
from app.repositories.social_repository import SocialRepository
from app.repositories.subscription_repository import SubscriptionRepository
from app.repositories.sync_repository import SyncRepository
from app.repositories.user_repository import UserRepository
from app.services.ai_service import AiService
from app.services.auth_service import AuthService
from app.services.cleaning_service import CleaningService
from app.services.contribution_service import ContributionService
from app.services.dispute_service import DisputeService
from app.services.export_service import ExportService
from app.services.house_service import HouseService
from app.services.invoice_service import InvoiceService
from app.services.lease_service import LeaseService
from app.services.legal_content_service import LegalContentService, SiteSettingsService
from app.services.meter_reading_service import MeterReadingService
from app.services.moderation_service import CertificationService, ModerationService
from app.services.notification_service import NotificationService
from app.services.payment_service import PaymentService
from app.services.pdf_service import PdfService
from app.services.subscription_service import SubscriptionService
from app.services.sync_service import SyncService
from app.services.wallet_service import WalletService

security_bearer = HTTPBearer(auto_error=False)


# ==============================================================================
# Injections de dépendances Repositories
# ==============================================================================

async def get_user_repository(db: AsyncSession = Depends(get_db)) -> UserRepository:
    return UserRepository(db)

async def get_house_repository(db: AsyncSession = Depends(get_db)) -> HouseRepository:
    return HouseRepository(db)

async def get_lease_repository(db: AsyncSession = Depends(get_db)) -> LeaseRepository:
    return LeaseRepository(db)

async def get_meter_reading_repository(db: AsyncSession = Depends(get_db)) -> MeterReadingRepository:
    return MeterReadingRepository(db)

async def get_contribution_repository(db: AsyncSession = Depends(get_db)) -> ContributionRepository:
    return ContributionRepository(db)

async def get_cleaning_repository(db: AsyncSession = Depends(get_db)) -> CleaningRepository:
    return CleaningRepository(db)

async def get_communication_repository(db: AsyncSession = Depends(get_db)) -> CommunicationRepository:
    return CommunicationRepository(db)

async def get_payment_repository(db: AsyncSession = Depends(get_db)) -> PaymentRepository:
    return PaymentRepository(db)

async def get_ai_repository(db: AsyncSession = Depends(get_db)) -> AiRepository:
    return AiRepository(db)

async def get_sync_repository(db: AsyncSession = Depends(get_db)) -> SyncRepository:
    return SyncRepository(db)

async def get_social_repository(db: AsyncSession = Depends(get_db)) -> SocialRepository:
    return SocialRepository(db)

async def get_subscription_repository(db: AsyncSession = Depends(get_db)) -> SubscriptionRepository:
    return SubscriptionRepository(db)

async def get_admin_repository(db: AsyncSession = Depends(get_db)) -> AdminRepository:
    return AdminRepository(db)

async def get_legal_settings_repository(db: AsyncSession = Depends(get_db)) -> LegalAndSettingsRepository:
    return LegalAndSettingsRepository(db)


# ==============================================================================
# Injections de dépendances Services
# ==============================================================================

async def get_auth_service(user_repo: UserRepository = Depends(get_user_repository)) -> AuthService:
    return AuthService(user_repo)

async def get_house_service(db: AsyncSession = Depends(get_db)) -> HouseService:
    return HouseService(db)

async def get_lease_service(db: AsyncSession = Depends(get_db)) -> LeaseService:
    return LeaseService(db)

async def get_meter_reading_service(db: AsyncSession = Depends(get_db)) -> MeterReadingService:
    return MeterReadingService(db)

async def get_invoice_service(db: AsyncSession = Depends(get_db)) -> InvoiceService:
    return InvoiceService(db)

async def get_contribution_service(db: AsyncSession = Depends(get_db)) -> ContributionService:
    return ContributionService(db)

async def get_cleaning_service(db: AsyncSession = Depends(get_db)) -> CleaningService:
    return CleaningService(db)

async def get_notification_service(db: AsyncSession = Depends(get_db)) -> NotificationService:
    return NotificationService(db)

async def get_dispute_service(db: AsyncSession = Depends(get_db)) -> DisputeService:
    return DisputeService(db)

async def get_wallet_service(db: AsyncSession = Depends(get_db)) -> WalletService:
    return WalletService(db)

async def get_payment_service(db: AsyncSession = Depends(get_db)) -> PaymentService:
    return PaymentService(db)

async def get_ai_service(db: AsyncSession = Depends(get_db)) -> AiService:
    return AiService(db)

async def get_sync_service(db: AsyncSession = Depends(get_db)) -> SyncService:
    return SyncService(db)

async def get_export_service(db: AsyncSession = Depends(get_db)) -> ExportService:
    return ExportService(db)

async def get_moderation_service(db: AsyncSession = Depends(get_db)) -> ModerationService:
    return ModerationService(db)

async def get_certification_service(db: AsyncSession = Depends(get_db)) -> CertificationService:
    return CertificationService(db)

async def get_subscription_service(db: AsyncSession = Depends(get_db)) -> SubscriptionService:
    return SubscriptionService(db)

async def get_legal_content_service(db: AsyncSession = Depends(get_db)) -> LegalContentService:
    return LegalContentService(db)

async def get_site_settings_service(db: AsyncSession = Depends(get_db)) -> SiteSettingsService:
    return SiteSettingsService(db)


# ==============================================================================
# Authentification et extraction de l'utilisateur courant (JWT)
# ==============================================================================

async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security_bearer),
    auth_service: AuthService = Depends(get_auth_service),
) -> User:
    if not credentials or not credentials.credentials:
        raise AuthenticationError("En-tête d'autorisation Bearer manquant ou invalide")

    token = credentials.credentials
    payload = decode_token(token, expected_type=TOKEN_TYPE_ACCESS)

    user_id_str = payload.get("sub")
    if not user_id_str:
        raise InvalidTokenError("Jeton d'accès incomplet")

    try:
        user_id = uuid.UUID(user_id_str)
    except ValueError as exc:
        raise InvalidTokenError("Identifiant utilisateur corrompu dans le jeton") from exc

    user = await auth_service.get_me(user_id)
    if user.status != UserStatus.ACTIF:
        raise PermissionDeniedError("Compte utilisateur inactif ou suspendu")

    return user


async def require_admin_user(
    current_user: User = Depends(get_current_user),
    admin_repo: AdminRepository = Depends(get_admin_repository),
) -> User:
    """Vérifie que l'utilisateur possède un rôle administratif valide."""
    role = await admin_repo.get_admin_role(current_user.id)
    if not role:
        raise PermissionDeniedError("Accès réservé aux administrateurs de la plateforme.")
    return current_user


def require_role(role_type: RoleType, entity_type: EntityType):
    async def role_checker(
        entity_id: uuid.UUID,
        current_user: User = Depends(get_current_user),
    ) -> User:
        has_role = any(
            r.entity_id == entity_id
            and r.entity_type == entity_type
            and r.role_type == role_type
            and r.status == RoleStatus.ACTIF
            for r in current_user.entity_roles
        )
        if not has_role:
            raise PermissionDeniedError(
                f"Accès refusé : rôle {role_type.value} requis sur cette ressource ({entity_type.value})."
            )
        return current_user

    return role_checker
