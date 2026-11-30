"""Seeder pour les bails."""
import uuid
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import LeaseStatus
from app.models.lease import Lease, LeaseSignature
from app.seeders.base_seeder import BaseSeeder


class LeaseSeeder(BaseSeeder):
    """Seeder pour les bails."""

    async def seed(self) -> None:
        """Crée les bails."""
        # Vérifier si des bails existent déjà
        existing = await self.session.execute(select(Lease))
        if existing.scalars().first():
            print("[SKIP]  Les bails existent déjà, seeding skippé")
            return

        today = date.today()
        start_date = today - timedelta(days=90)
        end_date = today + timedelta(days=270)

        leases = [
            # Bail pour Bob dans la Chambre 2
            Lease(
                id=uuid.UUID("50000000-0000-0000-0000-000000000001"),
                unit_id=uuid.UUID("20000000-0000-0000-0000-000000000002"),
                tenant_user_id=uuid.UUID("00000000-0000-0000-0000-000000000002"),
                previous_lease_id=None,
                start_date=start_date,
                end_date=end_date,
                status=LeaseStatus.ACTIF,
                rent_amount=Decimal("55000"),
                deposit_amount=Decimal("165000"),
                advance_amount=Decimal("55000"),
                extra_fees=Decimal("5000"),
                notice_period_days=30,
                pdf_url="https://via.placeholder.com/document?text=Bail+Bob",
            ),
            # Bail pour Diana dans l'Apt 101
            Lease(
                id=uuid.UUID("50000000-0000-0000-0000-000000000002"),
                unit_id=uuid.UUID("20000000-0000-0000-0000-000000000004"),
                tenant_user_id=uuid.UUID("00000000-0000-0000-0000-000000000004"),
                previous_lease_id=None,
                start_date=start_date,
                end_date=end_date,
                status=LeaseStatus.ACTIF,
                rent_amount=Decimal("60000"),
                deposit_amount=Decimal("180000"),
                advance_amount=Decimal("60000"),
                extra_fees=Decimal("5000"),
                notice_period_days=30,
                pdf_url="https://via.placeholder.com/document?text=Bail+Diana",
            ),
        ]

        for lease in leases:
            self.session.add(lease)

        # Créer les signatures (bailleur et locataire)
        now = datetime.now(timezone.utc)
        signatures = [
            # Signatures du bail de Bob
            LeaseSignature(
                id=uuid.UUID("60000000-0000-0000-0000-000000000001"),
                lease_id=uuid.UUID("50000000-0000-0000-0000-000000000001"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),  # Alice (bailleur)
                signed_at=now - timedelta(days=90),
                signature_data="signature_alice_base64_encoded",
                ip_address="192.168.1.100",
            ),
            LeaseSignature(
                id=uuid.UUID("60000000-0000-0000-0000-000000000002"),
                lease_id=uuid.UUID("50000000-0000-0000-0000-000000000001"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000002"),  # Bob (locataire)
                signed_at=now - timedelta(days=89),
                signature_data="signature_bob_base64_encoded",
                ip_address="192.168.1.101",
            ),
            # Signatures du bail de Diana
            LeaseSignature(
                id=uuid.UUID("60000000-0000-0000-0000-000000000003"),
                lease_id=uuid.UUID("50000000-0000-0000-0000-000000000002"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000005"),  # Eric (bailleur)
                signed_at=now - timedelta(days=90),
                signature_data="signature_eric_base64_encoded",
                ip_address="192.168.1.102",
            ),
            LeaseSignature(
                id=uuid.UUID("60000000-0000-0000-0000-000000000004"),
                lease_id=uuid.UUID("50000000-0000-0000-0000-000000000002"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000004"),  # Diana (locataire)
                signed_at=now - timedelta(days=89),
                signature_data="signature_diana_base64_encoded",
                ip_address="192.168.1.103",
            ),
        ]

        for signature in signatures:
            self.session.add(signature)

        await self.commit()
        print(f"[OK] {len(leases)} bails et {len(signatures)} signatures créés")
