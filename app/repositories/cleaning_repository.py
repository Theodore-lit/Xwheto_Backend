"""Repository — Salubrité (calendrier et tours individuels)."""
import uuid
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.contribution import CleaningSchedule, CleaningTurn
from app.models.enums import TurnStatus
from app.repositories.base import BaseRepository


class CleaningRepository(BaseRepository[CleaningSchedule]):
    """Accès base de données pour la salubrité collective."""

    def __init__(self, db) -> None:
        super().__init__(CleaningSchedule, db)

    async def get_schedule_by_house(self, house_id: uuid.UUID) -> CleaningSchedule | None:
        """Récupère le calendrier de nettoyage configuré pour une maison."""
        stmt = (
            select(CleaningSchedule)
            .where(CleaningSchedule.house_id == house_id)
            .order_by(CleaningSchedule.created_at.desc())
            .limit(1)
        )
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def get_turns_by_schedule(self, schedule_id: uuid.UUID) -> list[CleaningTurn]:
        """Liste tous les tours prévus ou passés d'un planning."""
        stmt = (
            select(CleaningTurn)
            .where(CleaningTurn.cleaning_schedule_id == schedule_id)
            .order_by(CleaningTurn.scheduled_date.asc())
        )
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def get_turn_by_id(self, turn_id: uuid.UUID) -> CleaningTurn | None:
        """Récupère un tour de nettoyage spécifique."""
        return await self.db.get(CleaningTurn, turn_id)

    async def get_upcoming_turns(self, target_date: date) -> list[CleaningTurn]:
        """Tours de salubrité prévus à une date spécifique pour les notifications automatiques."""
        stmt = (
            select(CleaningTurn)
            .where(
                CleaningTurn.scheduled_date == target_date,
                CleaningTurn.status == TurnStatus.A_FAIRE,
            )
        )
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def add_turns(self, turns: list[CleaningTurn]) -> None:
        """Persiste une liste de tours de salubrité générés par la rotation."""
        self.db.add_all(turns)
        await self.db.flush()
