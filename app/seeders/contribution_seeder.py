"""Seeder pour les cotisations et nettoyage."""
import uuid
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import ContributionPaymentStatus, ContributionStatus, TurnStatus
from app.models.contribution import Contribution, ContributionPayment, CleaningSchedule, CleaningTurn
from app.seeders.base_seeder import BaseSeeder


class ContributionSeeder(BaseSeeder):
    """Seeder pour les cotisations et nettoyage."""

    async def seed(self) -> None:
        """Crée les cotisations collectives et plannings de nettoyage."""
        # Vérifier si des cotisations existent
        existing = await self.session.execute(select(Contribution))
        if existing.scalars().first():
            print("[SKIP]  Les cotisations existent déjà, seeding skippé")
            return

        now = datetime.now(timezone.utc)
        today = now.date()

        # Créer les cotisations collectives
        contributions = [
            Contribution(
                id=uuid.UUID("f0000000-0000-0000-0000-000000000001"),
                house_id=uuid.UUID("10000000-0000-0000-0000-000000000001"),
                created_by=uuid.UUID("00000000-0000-0000-0000-000000000001"),  # Alice
                title="Réparation du portail",
                description="Cotisation pour la réparation du portail endommagé",
                amount_per_unit=Decimal("11000"),  # Par unité
                due_date=today + timedelta(days=20),
                status=ContributionStatus.OUVERTE,
            ),
            Contribution(
                id=uuid.UUID("f0000000-0000-0000-0000-000000000002"),
                house_id=uuid.UUID("10000000-0000-0000-0000-000000000002"),
                created_by=uuid.UUID("00000000-0000-0000-0000-000000000005"),  # Eric
                title="Peinture des couloirs",
                description="Cotisation pour la peinture des couloirs",
                amount_per_unit=Decimal("30000"),
                due_date=today - timedelta(days=5),
                status=ContributionStatus.CLOTUREE,
            ),
        ]

        for contribution in contributions:
            self.session.add(contribution)

        # Créer les paiements de cotisations
        payments = [
            ContributionPayment(
                id=uuid.UUID("f1000000-0000-0000-0000-000000000001"),
                contribution_id=uuid.UUID("f0000000-0000-0000-0000-000000000001"),
                unit_id=uuid.UUID("20000000-0000-0000-0000-000000000002"),  # Unit de Bob
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000002"),  # Bob
                amount=Decimal("11000"),
                status=ContributionPaymentStatus.PAYE,
                paid_at=now - timedelta(days=8),
                payment_method="fedapay",
            ),
            ContributionPayment(
                id=uuid.UUID("f1000000-0000-0000-0000-000000000002"),
                contribution_id=uuid.UUID("f0000000-0000-0000-0000-000000000002"),
                unit_id=uuid.UUID("20000000-0000-0000-0000-000000000004"),  # Unit de Diana
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000004"),  # Diana
                amount=Decimal("30000"),
                status=ContributionPaymentStatus.PAYE,
                paid_at=now - timedelta(days=25),
                payment_method="fedapay",
            ),
        ]

        for payment in payments:
            self.session.add(payment)

        # Créer les plannings de nettoyage
        schedules = [
            CleaningSchedule(
                id=uuid.UUID("f2000000-0000-0000-0000-000000000001"),
                house_id=uuid.UUID("10000000-0000-0000-0000-000000000001"),
                frequency="hebdomadaire",
                spaces=["parties communes", "couloirs", "cuisine"],
            ),
            CleaningSchedule(
                id=uuid.UUID("f2000000-0000-0000-0000-000000000002"),
                house_id=uuid.UUID("10000000-0000-0000-0000-000000000002"),
                frequency="hebdomadaire",
                spaces=["escaliers", "hall", "garage"],
            ),
        ]

        for schedule in schedules:
            self.session.add(schedule)

        # Créer les tours de nettoyage
        turns = [
            CleaningTurn(
                id=uuid.UUID("f3000000-0000-0000-0000-000000000001"),
                cleaning_schedule_id=uuid.UUID("f2000000-0000-0000-0000-000000000001"),
                unit_id=uuid.UUID("20000000-0000-0000-0000-000000000002"),  # Unit de Bob
                scheduled_date=today + timedelta(days=7),
                status=TurnStatus.A_FAIRE,
            ),
            CleaningTurn(
                id=uuid.UUID("f3000000-0000-0000-0000-000000000002"),
                cleaning_schedule_id=uuid.UUID("f2000000-0000-0000-0000-000000000001"),
                unit_id=uuid.UUID("20000000-0000-0000-0000-000000000001"),  # Unit 1
                scheduled_date=today + timedelta(days=14),
                status=TurnStatus.A_FAIRE,
            ),
            CleaningTurn(
                id=uuid.UUID("f3000000-0000-0000-0000-000000000003"),
                cleaning_schedule_id=uuid.UUID("f2000000-0000-0000-0000-000000000002"),
                unit_id=uuid.UUID("20000000-0000-0000-0000-000000000004"),  # Unit de Diana
                scheduled_date=today + timedelta(days=7),
                status=TurnStatus.FAIT,
                completed_by_user_id=uuid.UUID("00000000-0000-0000-0000-000000000004"),
                completed_at=now - timedelta(days=1),
            ),
        ]

        for turn in turns:
            self.session.add(turn)

        await self.commit()
        print(
            f"[OK] {len(contributions)} cotisations, {len(payments)} paiements, "
            f"{len(schedules)} plannings et {len(turns)} tours créés"
        )
