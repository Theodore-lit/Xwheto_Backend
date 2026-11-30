"""Repository — Logs de synchronisation offline (idempotence & résolution conflits)."""
import uuid
from datetime import datetime

from sqlalchemy import select

from app.models.admin import SyncLog
from app.repositories.base import BaseRepository


class SyncRepository(BaseRepository[SyncLog]):
    """Accès données pour la synchronisation hors-ligne (Module M)."""

    def __init__(self, db) -> None:
        super().__init__(SyncLog, db)

    async def get_by_client_request_id(self, client_request_id: uuid.UUID) -> SyncLog | None:
        """Vérifie si une requête client a déjà été synchronisée (idempotence)."""
        stmt = select(SyncLog).where(SyncLog.client_request_id == client_request_id)
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def add_sync_log(self, sync_log: SyncLog) -> SyncLog:
        """Enregistre le résultat d'une synchronisation."""
        self.db.add(sync_log)
        await self.db.flush()
        await self.db.refresh(sync_log)
        return sync_log

    async def get_user_sync_history(self, user_id: uuid.UUID, limit: int = 50) -> list[SyncLog]:
        """Historique des synchronisations d'un utilisateur."""
        stmt = (
            select(SyncLog)
            .where(SyncLog.user_id == user_id)
            .order_by(SyncLog.server_timestamp.desc())
            .limit(limit)
        )
        res = await self.db.execute(stmt)
        return list(res.scalars().all())
