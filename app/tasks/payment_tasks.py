"""Tâches asynchrones — Relances graduées et génération du reçu de paiement."""
import asyncio
import logging
import uuid
from datetime import date, datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger("xweto.payment_tasks")


async def generate_receipt_task(payment_id: uuid.UUID, db: AsyncSession) -> None:
    """Tâche d'arrière-plan pour générer le reçu PDF après paiement confirmé."""
    from app.models.enums import PaymentStatus
    from app.models.house import House, Unit
    from app.models.lease import Lease
    from app.models.user import User
    from app.repositories.payment_repository import PaymentRepository
    from app.services.pdf_service import PdfService

    try:
        pay_repo = PaymentRepository(db)
        payment = await pay_repo.get_by_id(payment_id)
        if not payment or payment.status != PaymentStatus.REUSSI:
            return

        lease = await db.get(Lease, payment.lease_id)
        if not lease:
            return

        unit = await db.get(Unit, lease.unit_id)
        house = await db.get(House, unit.house_id) if unit else None
        tenant = await db.get(User, lease.tenant_user_id)
        owner = await db.get(User, house.owner_user_id) if house else None

        pdf_service = PdfService()
        receipt_url = await asyncio.to_thread(
            pdf_service.create_payment_receipt,
            payment_id=payment.id,
            tenant_name=tenant.full_name if tenant else "Locataire",
            owner_name=owner.full_name if owner else "Bailleur",
            unit_label=unit.label if unit else "Unité",
            house_name=house.name if house else "Maison",
            amount=payment.amount,
            payment_method=payment.payment_method.value,
            paid_at=payment.paid_at or datetime.now(timezone.utc),
        )

        payment.receipt_pdf_url = receipt_url
        await db.flush()
        await db.commit()
        logger.info("Reçu généré avec succès pour le paiement %s: %s", payment.id, receipt_url)
    except Exception as exc:
        logger.error("Erreur lors de la génération du reçu PDF pour %s: %s", payment_id, exc, exc_info=True)
        await db.rollback()


async def execute_graduated_payment_reminders_task(db: AsyncSession) -> None:
    """Tâche périodique : relances graduées (Niveau 1, 2, 3) pour loyers impayés."""
    from app.models.enums import Channel, LeaseStatus
    from app.models.house import Unit
    from app.models.lease import Lease
    from app.models.payment import PaymentReminder
    from app.repositories.payment_repository import PaymentRepository
    from app.services.notification_service import NotificationService
    from sqlalchemy import select

    try:
        pay_repo = PaymentRepository(db)
        notif_service = NotificationService(db)

        current_period = date.today().strftime("%Y-%m")
        day_of_month = date.today().day

        # Recherche de tous les baux actifs
        stmt = select(Lease).where(Lease.status == LeaseStatus.ACTIF)
        res = await db.execute(stmt)
        leases = list(res.scalars().all())

        for lease in leases:
            # Vérifie si le loyer de ce mois a déjà été payé
            payments = await pay_repo.get_payments_for_lease(lease.id)
            paid_this_month = any(
                p.paid_at and p.paid_at.strftime("%Y-%m") == current_period
                for p in payments
            )
            if paid_this_month:
                continue

            # Calendrier des relances :
            # J+1 (ex: le 6) -> Niveau 1
            # J+5 (ex: le 10) -> Niveau 2
            # J+10 (ex: le 15) -> Niveau 3
            level_to_send = None
            if day_of_month >= 15:
                level_to_send = 3
            elif day_of_month >= 10:
                level_to_send = 2
            elif day_of_month >= 6:
                level_to_send = 1

            if not level_to_send:
                continue

            # Vérifie si la relance de ce niveau a déjà été transmise
            existing = await pay_repo.get_reminder(lease.id, current_period, level_to_send)
            if existing:
                continue

            # Envoi de la notification
            reminder = PaymentReminder(
                lease_id=lease.id,
                period_label=current_period,
                level=level_to_send,
            )
            await pay_repo.add_reminder(reminder)

            messages = {
                1: f"Rappel amical : Votre loyer pour la période {current_period} est exigible.",
                2: f"Deuxième rappel : Le paiement de votre loyer ({current_period}) est en retard. Merci de régulariser.",
                3: f"Avis urgent de relance : Impayé constaté pour la période {current_period}. Veuillez procéder au règlement sans délai.",
            }

            await notif_service.send_notification(
                user_id=lease.tenant_user_id,
                event_type="loyer_rappel",
                title=f"Relance de paiement (Niveau {level_to_send})",
                message=messages[level_to_send],
                channels=[Channel.PUSH, Channel.SMS],
            )

        await db.commit()
    except Exception as exc:
        logger.error("Erreur lors des relances graduées: %s", exc, exc_info=True)
        await db.rollback()
