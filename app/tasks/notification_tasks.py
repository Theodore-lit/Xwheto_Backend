"""Tâches asynchrones — Envoi de notifications et rappels automatiques."""
import logging
import uuid
from datetime import date, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger("xweto.tasks")


async def notify_contribution_created_task(contribution_id: uuid.UUID, db: AsyncSession) -> None:
    """Notifie les résidents lors de la création d'une nouvelle cotisation collective."""
    from app.models.enums import Channel
    from app.repositories.contribution_repository import ContributionRepository
    from app.repositories.house_repository import HouseRepository
    from app.services.notification_service import NotificationService

    try:
        contrib_repo = ContributionRepository(db)
        house_repo = HouseRepository(db)
        notif_service = NotificationService(db)

        contrib = await contrib_repo.get_by_id_with_payments(contribution_id)
        if not contrib:
            return

        for payment in contrib.payments:
            lease = await house_repo.get_active_lease_for_unit(payment.unit_id)
            if lease:
                await notif_service.send_notification(
                    user_id=lease.tenant_user_id,
                    event_type="cotisation",
                    title="Nouvelle cotisation collective",
                    message=f"Une cotisation '{contrib.title}' d'un montant de {contrib.amount_per_unit} FCFA est requise.",
                    channels=[Channel.PUSH, Channel.SMS],
                )
    except Exception as exc:
        logger.error("Erreur dans notify_contribution_created_task: %s", exc, exc_info=True)


async def send_cleaning_turn_reminders_task(db: AsyncSession) -> None:
    """Rappel automatique la veille du tour de salubrité planifié."""
    from app.models.enums import Channel
    from app.repositories.cleaning_repository import CleaningRepository
    from app.repositories.house_repository import HouseRepository
    from app.services.notification_service import NotificationService

    try:
        clean_repo = CleaningRepository(db)
        house_repo = HouseRepository(db)
        notif_service = NotificationService(db)

        # Cible les tours prévus demain
        target_date = date.today() + timedelta(days=1)
        turns = await clean_repo.get_upcoming_turns(target_date)

        for turn in turns:
            lease = await house_repo.get_active_lease_for_unit(turn.unit_id)
            if lease:
                await notif_service.send_notification(
                    user_id=lease.tenant_user_id,
                    event_type="salubrite",
                    title="Rappel : Tour de salubrité demain",
                    message="Votre unité est désignée pour le tour de salubrité prévu demain. Merci de téléverser la photo justificative une fois achevé.",
                    channels=[Channel.PUSH, Channel.SMS],
                )
    except Exception as exc:
        logger.error("Erreur dans send_cleaning_turn_reminders_task: %s", exc, exc_info=True)
