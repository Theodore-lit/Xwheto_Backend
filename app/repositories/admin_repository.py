"""Repository — Administration, Support, Audit et Rôles Admin."""
import uuid

from sqlalchemy import select

from app.models.admin import AdminRole, AuditLog, SupportTicket
from app.models.enums import AdminRoleType, TicketStatus
from app.repositories.base import BaseRepository


class AdminRepository(BaseRepository[SupportTicket]):
    """Accès données pour les tickets de support, logs d'audit et rôles admin."""

    def __init__(self, db) -> None:
        super().__init__(SupportTicket, db)

    async def get_admin_role(self, user_id: uuid.UUID) -> AdminRole | None:
        """Vérifie si un utilisateur dispose d'un rôle d'administration."""
        stmt = select(AdminRole).where(AdminRole.user_id == user_id)
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def add_audit_log(self, log: AuditLog) -> AuditLog:
        """Enregistre un événement d'audit irrévocable (append-only)."""
        self.db.add(log)
        await self.db.flush()
        return log

    async def get_user_tickets(self, user_id: uuid.UUID) -> list[SupportTicket]:
        stmt = (
            select(SupportTicket)
            .where(SupportTicket.user_id == user_id)
            .order_by(SupportTicket.created_at.desc())
        )
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def get_open_tickets(self) -> list[SupportTicket]:
        stmt = (
            select(SupportTicket)
            .where(SupportTicket.status.in_([TicketStatus.OUVERT, TicketStatus.EN_COURS]))
            .order_by(SupportTicket.created_at.asc())
        )
        res = await self.db.execute(stmt)
        return list(res.scalars().all())
