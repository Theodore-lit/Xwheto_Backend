"""Repository — Documents légaux (CGU/PC versionnés) et paramètres du site."""
import uuid

from sqlalchemy import select

from app.models.admin import LegalDocument, SiteSetting
from app.models.enums import LegalDocType
from app.repositories.base import BaseRepository


class LegalAndSettingsRepository(BaseRepository[LegalDocument]):
    """Accès aux documents légaux versionnés et aux paramètres clés-valeurs."""

    def __init__(self, db) -> None:
        super().__init__(LegalDocument, db)

    # -------------------------------------------------------------------------
    # Documents légaux
    # -------------------------------------------------------------------------
    async def get_latest_legal_document(self, doc_type: LegalDocType) -> LegalDocument | None:
        """Récupère la dernière version publiée d'un document légal."""
        stmt = (
            select(LegalDocument)
            .where(LegalDocument.type == doc_type, LegalDocument.published_at.is_not(None))
            .order_by(LegalDocument.version.desc())
            .limit(1)
        )
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def get_all_versions_of_document(self, doc_type: LegalDocType) -> list[LegalDocument]:
        stmt = (
            select(LegalDocument)
            .where(LegalDocument.type == doc_type)
            .order_by(LegalDocument.version.desc())
        )
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def get_max_version_number(self, doc_type: LegalDocType) -> int:
        stmt = (
            select(LegalDocument.version)
            .where(LegalDocument.type == doc_type)
            .order_by(LegalDocument.version.desc())
            .limit(1)
        )
        res = await self.db.execute(stmt)
        v = res.scalar_one_or_none()
        return v or 0

    async def add_legal_document(self, doc: LegalDocument) -> LegalDocument:
        self.db.add(doc)
        await self.db.flush()
        await self.db.refresh(doc)
        return doc

    # -------------------------------------------------------------------------
    # Paramètres du site
    # -------------------------------------------------------------------------
    async def get_all_settings(self) -> list[SiteSetting]:
        stmt = select(SiteSetting)
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def get_setting_by_key(self, key: str) -> SiteSetting | None:
        stmt = select(SiteSetting).where(SiteSetting.key == key)
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def set_setting(self, setting: SiteSetting) -> SiteSetting:
        self.db.add(setting)
        await self.db.flush()
        await self.db.refresh(setting)
        return setting
