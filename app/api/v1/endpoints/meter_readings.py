"""Endpoints API v1 — Relevés d'index et factures."""
import uuid

from fastapi import APIRouter, Depends, status

from app.api.v1.dependencies import (
    get_current_user,
    get_invoice_service,
    get_meter_reading_service,
)
from app.models.user import User
from app.requests.meter_readings import (
    ReviewMeterReadingRequest,
    SubmitMeterReadingRequest,
)
from app.resources.meter_reading import InvoiceResource, MeterReadingResource
from app.services.invoice_service import InvoiceService
from app.services.meter_reading_service import MeterReadingService

router = APIRouter()


@router.post(
    "",
    response_model=MeterReadingResource,
    status_code=status.HTTP_201_CREATED,
    summary="Soumettre un relevé d'index",
    description="Enregistre un relevé de compteur (électricité ou eau) avec photo et valeur.",
)
async def submit_meter_reading(
    payload: SubmitMeterReadingRequest,
    current_user: User = Depends(get_current_user),
    service: MeterReadingService = Depends(get_meter_reading_service),
) -> MeterReadingResource:
    reading = await service.submit_reading(current_user, payload)
    return MeterReadingResource.model_validate(reading)


@router.get(
    "/leases/{lease_id}",
    response_model=list[MeterReadingResource],
    summary="Lister les relevés d'un bail",
    description="Retourne tous les relevés d'un bail spécifique.",
)
async def list_readings_for_lease(
    lease_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    service: MeterReadingService = Depends(get_meter_reading_service),
) -> list[MeterReadingResource]:
    readings = await service.get_readings_for_lease(current_user, lease_id)
    return [MeterReadingResource.model_validate(r) for r in readings]


@router.get(
    "/{reading_id}",
    response_model=MeterReadingResource,
    summary="Détails d'un relevé",
    description="Récupère les détails d'un relevé de compteur.",
)
async def get_reading(
    reading_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    service: MeterReadingService = Depends(get_meter_reading_service),
) -> MeterReadingResource:
    reading = await service.get_reading(current_user, reading_id)
    return MeterReadingResource.model_validate(reading)


@router.post(
    "/{reading_id}/review",
    response_model=MeterReadingResource,
    summary="Validation croisée d'un relevé (approbation ou contestation)",
    description="Permet à la partie adverse de valider ou contester le relevé (validation croisée stricte).",
)
async def review_meter_reading(
    reading_id: uuid.UUID,
    payload: ReviewMeterReadingRequest,
    current_user: User = Depends(get_current_user),
    service: MeterReadingService = Depends(get_meter_reading_service),
) -> MeterReadingResource:
    reading = await service.review_reading(current_user, reading_id, payload)
    return MeterReadingResource.model_validate(reading)


@router.get(
    "/{reading_id}/invoice",
    response_model=InvoiceResource,
    summary="Facture associée à un relevé",
    description="Récupère la facture générée automatiquement suite à l'approbation d'un relevé.",
)
async def get_invoice_for_reading(
    reading_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    invoice_service: InvoiceService = Depends(get_invoice_service),
    meter_service: MeterReadingService = Depends(get_meter_reading_service),
) -> InvoiceResource:
    # Vérification d'accès via le relevé
    await meter_service.get_reading(current_user, reading_id)
    invoice = await invoice_service.meter_repo.get_invoice_by_reading(reading_id)
    if invoice is None:
        from app.core.exceptions import NotFoundError
        raise NotFoundError("Aucune facture trouvée pour ce relevé.")
    return InvoiceResource.model_validate(invoice)
