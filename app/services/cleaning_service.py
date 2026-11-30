"""Service — Salubrité (rotation équitable des tours de nettoyage)."""
import uuid
from datetime import date, datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError
from app.models.contribution import CleaningSchedule, CleaningTurn
from app.models.enums import TurnStatus
from app.models.user import User
from app.repositories.cleaning_repository import CleaningRepository
from app.repositories.house_repository import HouseRepository
from app.requests.communication import CompleteCleaningTurnRequest, CreateCleaningScheduleRequest


class CleaningService:
    """Planification et suivi des tours de salubrité."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.clean_repo = CleaningRepository(db)
        self.house_repo = HouseRepository(db)

    async def create_or_update_schedule(
        self, user: User, req: CreateCleaningScheduleRequest
    ) -> CleaningSchedule:
        """Configure le calendrier et génère la rotation équitable des tours."""
        house = await self.house_repo.get_by_id(req.house_id)
        if not house:
            raise NotFoundError("Maison introuvable.")

        if house.owner_user_id != user.id:
            raise PermissionDeniedError("Seul le bailleur peut configurer le planning de salubrité.")

        # Récupération ou création du calendrier
        schedule = await self.clean_repo.get_schedule_by_house(req.house_id)
        if not schedule:
            schedule = CleaningSchedule(
                house_id=req.house_id,
                frequency=req.frequency,
                spaces=req.spaces,
            )
            self.db.add(schedule)
            await self.db.flush()
            await self.db.refresh(schedule)
        else:
            schedule.frequency = req.frequency
            schedule.spaces = req.spaces
            await self.db.flush()

        # Unités participantes (si non fournies, on prend toutes les unités de la maison)
        unit_ids = req.rotation_unit_ids
        if not unit_ids:
            all_units = await self.house_repo.get_units_by_house(req.house_id)
            unit_ids = [u.id for u in all_units]

        if not unit_ids:
            raise ConflictError("Aucune unité disponible pour le tour de rôle.")

        # Génération équitable des tours sur un cycle (ex: 8 semaines à raison d'une fois par semaine)
        delta_days = 7 if req.frequency == "hebdomadaire" else 14
        turns = []
        current_date = req.start_date

        # Génère au moins 2 cycles complets de rotation
        for cycle in range(2):
            for unit_id in unit_ids:
                turn = CleaningTurn(
                    cleaning_schedule_id=schedule.id,
                    unit_id=unit_id,
                    scheduled_date=current_date,
                    status=TurnStatus.A_FAIRE,
                )
                turns.append(turn)
                current_date += timedelta(days=delta_days)

        await self.clean_repo.add_turns(turns)
        return schedule

    async def get_schedule(self, house_id: uuid.UUID) -> tuple[CleaningSchedule | None, list[CleaningTurn]]:
        """Récupère le calendrier et les tours d'une maison."""
        schedule = await self.clean_repo.get_schedule_by_house(house_id)
        if not schedule:
            return None, []
        turns = await self.clean_repo.get_turns_by_schedule(schedule.id)
        return schedule, turns

    async def complete_turn(
        self, user: User, turn_id: uuid.UUID, req: CompleteCleaningTurnRequest
    ) -> CleaningTurn:
        """Valide qu'un tour de salubrité a été réalisé."""
        turn = await self.clean_repo.get_turn_by_id(turn_id)
        if not turn:
            raise NotFoundError("Tour de salubrité introuvable.")

        if turn.status == TurnStatus.FAIT:
            raise ConflictError("Ce tour est déjà marqué comme terminé.")

        turn.status = TurnStatus.FAIT
        turn.completed_by_user_id = user.id
        turn.completed_at = datetime.now(timezone.utc)
        turn.photo_url = req.photo_url

        await self.db.flush()
        await self.db.refresh(turn)
        return turn
