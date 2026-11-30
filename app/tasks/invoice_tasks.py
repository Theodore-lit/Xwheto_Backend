"""Tâche asynchrone — Génération de facture après approbation d'un relevé d'index."""
import logging
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)


async def generate_invoice_task(
    meter_reading_id: uuid.UUID, db: AsyncSession
) -> None:
    """Génère la facture suite à l'approbation d'un relevé d'index.

    Cette tâche est déclenchée par MeterReadingService.review_reading()
    après un statut APPROUVE. Elle s'exécute en arrière-plan via asyncio.create_task().

    Si la génération PDF est nécessaire à terme, elle doit être exécutée
    dans un thread pool (run_in_executor) car les librairies PDF sont bloquantes.
    """
    from app.services.invoice_service import InvoiceService

    try:
        invoice_service = InvoiceService(db)
        invoice = await invoice_service.generate_invoice(meter_reading_id)
        logger.info(
            "Facture générée avec succès | reading_id=%s invoice_id=%s montant=%s",
            meter_reading_id,
            invoice.id,
            invoice.amount,
        )
        # Commit de la facture dans la session existante
        await db.commit()
    except Exception as exc:
        logger.error(
            "Échec de la génération de facture | reading_id=%s erreur=%s",
            meter_reading_id,
            exc,
            exc_info=True,
        )
        await db.rollback()
