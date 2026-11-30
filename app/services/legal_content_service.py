"""Service — Gestion des documents légaux (versioning CGU / PC) et paramètres du site."""
import uuid
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, PermissionDeniedError
from app.models.admin import LegalDocument, SiteSetting
from app.models.enums import AdminRoleType, LegalDocType
from app.models.user import User
from app.repositories.admin_repository import AdminRepository
from app.repositories.legal_settings_repository import LegalAndSettingsRepository
from app.requests.admin import CreateLegalDocumentRequest, UpdateSiteSettingRequest


class LegalContentService:
    """Gestion des documents légaux versionnés (CGU, Politique de confidentialité)."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = LegalAndSettingsRepository(db)
        self.admin_repo = AdminRepository(db)

    async def get_latest_document(self, doc_type: LegalDocType) -> LegalDocument:
        """Endpoint public : récupération de la dernière version en vigueur."""
        doc = await self.repo.get_latest_legal_document(doc_type)
        if not doc:
            raise NotFoundError(f"Aucun document publié trouvé pour {doc_type.value}.")
        return doc

    async def create_new_version(self, admin_user: User, req: CreateLegalDocumentRequest) -> LegalDocument:
        """Création d'une nouvelle version incrémentée (protégée admin)."""
        admin_role = await self.admin_repo.get_admin_role(admin_user.id)
        if not admin_role or admin_role.role not in (AdminRoleType.SUPER_ADMIN, AdminRoleType.MODERATEUR):
            raise PermissionDeniedError("Droits administrateur insuffisants pour modifier les documents légaux.")

        current_max = await self.repo.get_max_version_number(req.type)
        new_version = current_max + 1

        now = datetime.now(timezone.utc)
        doc = LegalDocument(
            type=req.type,
            content=req.content,
            version=new_version,
            published_at=now if req.publish_now else None,
            created_by_admin_id=admin_user.id,
        )
        return await self.repo.add_legal_document(doc)


class SiteSettingsService:
    """Gestion des paramètres dynamiques de l'application."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = LegalAndSettingsRepository(db)
        self.admin_repo = AdminRepository(db)

    async def get_all_settings(self) -> dict[str, any]:
        """Lecture publique des paramètres du site (landing page, configurations globales)."""
        settings_list = await self.repo.get_all_settings()
        return {s.key: s.value for s in settings_list}

    async def update_setting(self, admin_user: User, req: UpdateSiteSettingRequest) -> SiteSetting:
        """Mise à jour d'un paramètre (protégée admin)."""
        admin_role = await self.admin_repo.get_admin_role(admin_user.id)
        if not admin_role or admin_role.role != AdminRoleType.SUPER_ADMIN:
            raise PermissionDeniedError("Rôle Super Admin requis pour modifier les paramètres globaux.")

        setting = await self.repo.get_setting_by_key(req.key)
        if not setting:
            setting = SiteSetting(
                key=req.key,
                value=req.value,
                updated_by_admin_id=admin_user.id,
            )
        else:
            setting.value = req.value
            setting.updated_by_admin_id = admin_user.id

        return await self.repo.set_setting(setting)
