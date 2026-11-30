"""Seeder pour les relevés de compteurs et factures."""
import uuid
from datetime import datetime, timedelta, timezone, date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import MeterType, ReadingStatus
from app.models.meter_reading import MeterReading, Invoice
from app.seeders.base_seeder import BaseSeeder


class MeterReadingSeeder(BaseSeeder):
    """Seeder pour les relevés de compteurs."""

    async def seed(self) -> None:
        """Crée les relevés de compteurs."""
        # Vérifier si des relevés existent
        existing = await self.session.execute(select(MeterReading))
        if existing.scalars().first():
            print("[SKIP] Les relevés de compteurs existent déjà, seeding skippé")
            return

        now = datetime.now(timezone.utc)
        today = now.date()

        # Créer les relevés de compteurs
        readings = [
            MeterReading(
                id=uuid.UUID("d0000000-0000-0000-0000-000000000001"),
                unit_id=uuid.UUID("20000000-0000-0000-0000-000000000002"),  # Unit de Bob
                lease_id=uuid.UUID("50000000-0000-0000-0000-000000000001"),
                type=MeterType.ELECTRICITE,
                value=Decimal("1250"),
                photo_url="https://via.placeholder.com/image?text=Meter+Elec+1",
                ocr_value=Decimal("1248"),
                ocr_confidence=Decimal("0.95"),
                submitted_by_user_id=uuid.UUID("00000000-0000-0000-0000-000000000002"),  # Bob
                status=ReadingStatus.APPROUVE,
                validated_by_user_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),  # Alice valide
                validated_at=now - timedelta(days=29),
            ),
            MeterReading(
                id=uuid.UUID("d0000000-0000-0000-0000-000000000002"),
                unit_id=uuid.UUID("20000000-0000-0000-0000-000000000002"),  # Unit de Bob
                lease_id=uuid.UUID("50000000-0000-0000-0000-000000000001"),
                type=MeterType.EAU,
                value=Decimal("120"),
                photo_url="https://via.placeholder.com/image?text=Meter+Eau+1",
                ocr_value=Decimal("120"),
                ocr_confidence=Decimal("0.98"),
                submitted_by_user_id=uuid.UUID("00000000-0000-0000-0000-000000000002"),  # Bob
                status=ReadingStatus.APPROUVE,
                validated_by_user_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),  # Alice valide
                validated_at=now - timedelta(days=29),
            ),
            MeterReading(
                id=uuid.UUID("d0000000-0000-0000-0000-000000000003"),
                unit_id=uuid.UUID("20000000-0000-0000-0000-000000000004"),  # Unit de Diana
                lease_id=uuid.UUID("50000000-0000-0000-0000-000000000002"),
                type=MeterType.ELECTRICITE,
                value=Decimal("2350"),
                photo_url="https://via.placeholder.com/image?text=Meter+Elec+2",
                ocr_value=Decimal("2355"),
                ocr_confidence=Decimal("0.92"),
                submitted_by_user_id=uuid.UUID("00000000-0000-0000-0000-000000000004"),  # Diana
                status=ReadingStatus.EN_ATTENTE,
            ),
        ]

        for reading in readings:
            self.session.add(reading)

        # Flush les readings pour que les IDs soient disponibles
        await self.session.flush()

        # Créer les factures
        invoices = [
            Invoice(
                id=uuid.UUID("e0000000-0000-0000-0000-000000000001"),
                meter_reading_id=uuid.UUID("d0000000-0000-0000-0000-000000000001"),
                unit_id=uuid.UUID("20000000-0000-0000-0000-000000000002"),
                lease_id=uuid.UUID("50000000-0000-0000-0000-000000000001"),
                amount=Decimal("75000"),  # Pour 250 unités à 300/unité
                period_start=today - timedelta(days=30),
                period_end=today,
                pdf_url="https://via.placeholder.com/pdf?text=Invoice+Elec",
                generated_at=now - timedelta(days=28),
            ),
            Invoice(
                id=uuid.UUID("e0000000-0000-0000-0000-000000000002"),
                meter_reading_id=uuid.UUID("d0000000-0000-0000-0000-000000000002"),
                unit_id=uuid.UUID("20000000-0000-0000-0000-000000000002"),
                lease_id=uuid.UUID("50000000-0000-0000-0000-000000000001"),
                amount=Decimal("10000"),  # Pour 20 unités à 500/unité
                period_start=today - timedelta(days=30),
                period_end=today,
                pdf_url="https://via.placeholder.com/pdf?text=Invoice+Eau",
                generated_at=now - timedelta(days=28),
            ),
        ]

        for invoice in invoices:
            self.session.add(invoice)

        await self.commit()
        print(
            f"[OK] {len(readings)} relevés de compteurs et {len(invoices)} factures créés"
        )
