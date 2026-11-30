"""Endpoints API v1 — Synchronisation par lot offline (Module M)."""
from fastapi import APIRouter, Depends, status

from app.api.v1.dependencies import get_current_user, get_sync_service
from app.models.user import User
from app.requests.payments import BatchSyncRequest
from app.resources.payment import BatchSyncResource
from app.services.sync_service import SyncService

router = APIRouter()


@router.post(
    "/batch",
    response_model=BatchSyncResource,
    status_code=status.HTTP_200_OK,
    summary="Synchronisation par lot offline",
    description="Synchronise les actions effectuées hors-ligne (relevés, salubrité) avec détection d'idempotence.",
)
async def batch_sync(
    payload: BatchSyncRequest,
    current_user: User = Depends(get_current_user),
    service: SyncService = Depends(get_sync_service),
) -> BatchSyncResource:
    return await service.process_batch_sync(current_user, payload)
