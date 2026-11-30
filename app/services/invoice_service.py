"""Service — Calcul et génération de factures suite à l'approbation d'un relevé."""
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.models.meter_reading import Invoice, MeterReading
from app.repositories.meter_reading_repository import MeterReadingRepository


# Tarifs par défaut (à terme : configurable par maison ou depuis un fichier de config)
ELECTRICITY_RATE_PER_KWH = Decimal("100")  # FCFA / kWh
WATER_RATE_PER_M3 = Decimal("500")         # FCFA / m³


class InvoiceService:
    """Calcule et crée les factures d'énergie."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.meter_repo = MeterReadingRepository(db)

    async def generate_invoice(self, meter_reading_id) -> Invoice:
        """Génère une facture après approbation d'un relevé.

        Récupère le relevé précédent approuvé pour calculer la consommation.
        Si aucun relevé précédent → montant = 0 (premier relevé de référence).
        """
        from app.models.enums import ReadingStatus

        reading = await self.meter_repo.get_by_id(meter_reading_id)
        if reading is None:
            raise NotFoundError("Relevé introuvable.")
        if reading.status != ReadingStatus.APPROUVE:
            raise ConflictError("La facture ne peut être générée que pour un relevé approuvé.")

        # Vérifie qu'une facture n'existe pas déjà (idempotence)
        existing = await self.meter_repo.get_invoice_by_reading(meter_reading_id)
        if existing is not None:
            return existing

        # Relevé précédent pour calculer la consommation
        previous = await self.meter_repo.get_last_approved_reading(
            reading.lease_id, reading.type
        )

        if previous is None or previous.id == reading.id:
            # Premier relevé : référence de base, montant nul
            consumption = Decimal("0")
            period_start = reading.created_at.date()
        else:
            consumption = max(Decimal("0"), reading.value - previous.value)
            period_start = previous.created_at.date()

        period_end = reading.created_at.date()

        # Calcul du montant selon le type de compteur
        from app.models.enums import MeterType
        if reading.type == MeterType.ELECTRICITE:
            amount = consumption * ELECTRICITY_RATE_PER_KWH
        else:  # EAU
            amount = consumption * WATER_RATE_PER_M3

        invoice = Invoice(
            meter_reading_id=reading.id,
            unit_id=reading.unit_id,
            lease_id=reading.lease_id,
            amount=amount,
            period_start=period_start,
            period_end=period_end,
            generated_at=datetime.now(timezone.utc),
        )
        return await self.meter_repo.add_invoice(invoice)
