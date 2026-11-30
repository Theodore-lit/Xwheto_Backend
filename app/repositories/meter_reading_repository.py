"""Repository — Relevés d'index et factures (accès DB pur, aucune logique métier)."""
import uuid

from sqlalchemy import select

from app.models.enums import ReadingStatus
from app.models.meter_reading import Invoice, MeterReading
from app.repositories.base import BaseRepository


class MeterReadingRepository(BaseRepository[MeterReading]):
    """Requêtes DB centrées sur les relevés de compteurs et les factures."""

    def __init__(self, db) -> None:
        super().__init__(MeterReading, db)

    # ------------------------------------------------------------------
    # Relevés
    # ------------------------------------------------------------------

    async def get_readings_for_lease(self, lease_id: uuid.UUID) -> list[MeterReading]:
        """Retourne tous les relevés d'un bail (cloisonnement US3.2)."""
        stmt = (
            select(MeterReading)
            .where(MeterReading.lease_id == lease_id)
            .order_by(MeterReading.created_at.desc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_reading_by_client_request_id(
        self, client_request_id: uuid.UUID
    ) -> MeterReading | None:
        """Récupère un relevé via son UUID client (idempotence hors-ligne)."""
        stmt = (
            select(MeterReading)
            .where(MeterReading.client_request_id == client_request_id)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_pending_readings_for_unit(
        self, unit_id: uuid.UUID
    ) -> list[MeterReading]:
        """Retourne les relevés EN_ATTENTE pour une unité (utile pour le bailleur)."""
        stmt = (
            select(MeterReading)
            .where(
                MeterReading.unit_id == unit_id,
                MeterReading.status == ReadingStatus.EN_ATTENTE,
            )
            .order_by(MeterReading.created_at.asc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_last_approved_reading(
        self,
        lease_id: uuid.UUID,
        meter_type,
    ) -> MeterReading | None:
        """Retourne le dernier relevé APPROUVE d'un type donné pour un bail.

        Utilisé pour calculer la consommation (delta entre deux relevés consécutifs).
        """
        from app.models.enums import MeterType
        stmt = (
            select(MeterReading)
            .where(
                MeterReading.lease_id == lease_id,
                MeterReading.type == meter_type,
                MeterReading.status == ReadingStatus.APPROUVE,
            )
            .order_by(MeterReading.created_at.desc())
            .limit(1)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    # ------------------------------------------------------------------
    # Factures
    # ------------------------------------------------------------------

    async def get_invoice_by_reading(
        self, meter_reading_id: uuid.UUID
    ) -> Invoice | None:
        """Récupère la facture générée pour un relevé approuvé."""
        stmt = (
            select(Invoice)
            .where(Invoice.meter_reading_id == meter_reading_id)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_invoice_by_id(self, invoice_id: uuid.UUID) -> Invoice | None:
        """Récupère une facture par son identifiant."""
        return await self.db.get(Invoice, invoice_id)

    async def get_invoices_for_lease(self, lease_id: uuid.UUID) -> list[Invoice]:
        """Retourne toutes les factures d'un bail (cloisonnement US3.2)."""
        stmt = (
            select(Invoice)
            .where(Invoice.lease_id == lease_id)
            .order_by(Invoice.period_start.desc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def add_invoice(self, invoice: Invoice) -> Invoice:
        """Persiste une nouvelle facture."""
        self.db.add(invoice)
        await self.db.flush()
        await self.db.refresh(invoice)
        return invoice
