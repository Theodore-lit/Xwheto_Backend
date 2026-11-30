"""Endpoints API v1 — Litiges et Xwétô-Assist."""
import uuid

from fastapi import APIRouter, Depends, status

from app.api.v1.dependencies import get_current_user, get_dispute_service
from app.models.user import User
from app.requests.communication import (
    OpenDisputeRequest,
    RequestAiRecommendationRequest,
    SendDisputeMessageRequest,
)
from app.resources.communication import (
    AiRecommendationResource,
    DisputeMessageResource,
    DisputeResource,
)
from app.services.dispute_service import DisputeService

router = APIRouter()


@router.post(
    "",
    response_model=DisputeResource,
    status_code=status.HTTP_201_CREATED,
    summary="Déclarer un litige",
    description="Ouvre un litige bilatéral avec preuve/justificatif obligatoire.",
)
async def open_dispute(
    payload: OpenDisputeRequest,
    current_user: User = Depends(get_current_user),
    service: DisputeService = Depends(get_dispute_service),
) -> DisputeResource:
    dispute = await service.open_dispute(current_user, payload)
    return DisputeResource.model_validate(dispute)


@router.get(
    "/{dispute_id}",
    response_model=DisputeResource,
    summary="Détails du litige",
    description="Consulte le litige et les échanges de messages (parties concernées uniquement).",
)
async def get_dispute(
    dispute_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    service: DisputeService = Depends(get_dispute_service),
) -> DisputeResource:
    dispute = await service.get_dispute(current_user, dispute_id)
    return DisputeResource.model_validate(dispute)


@router.post(
    "/{dispute_id}/messages",
    response_model=DisputeMessageResource,
    status_code=status.HTTP_201_CREATED,
    summary="Envoyer un message de litige",
    description="Ajoute un message et une éventuelle pièce jointe dans la discussion.",
)
async def send_dispute_message(
    dispute_id: uuid.UUID,
    payload: SendDisputeMessageRequest,
    current_user: User = Depends(get_current_user),
    service: DisputeService = Depends(get_dispute_service),
) -> DisputeMessageResource:
    msg = await service.send_message(current_user, dispute_id, payload)
    return DisputeMessageResource.model_validate(msg)


@router.post(
    "/{dispute_id}/resolve",
    response_model=DisputeResource,
    summary="Clôturer le litige à l'amiable",
    description="Marque le litige comme résolu de concert entre les parties.",
)
async def resolve_dispute(
    dispute_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    service: DisputeService = Depends(get_dispute_service),
) -> DisputeResource:
    dispute = await service.resolve_dispute(current_user, dispute_id)
    return DisputeResource.model_validate(dispute)


@router.post(
    "/{dispute_id}/ai-recommendation",
    response_model=AiRecommendationResource,
    status_code=status.HTTP_201_CREATED,
    summary="Solliciter Xwétô-Assist (recommandation IA)",
    description="Génère un avis consultatif neutre et non-contraignant sur la base du contexte et des règles.",
)
async def request_ai_recommendation(
    dispute_id: uuid.UUID,
    payload: RequestAiRecommendationRequest,
    current_user: User = Depends(get_current_user),
    service: DisputeService = Depends(get_dispute_service),
) -> AiRecommendationResource:
    rec = await service.generate_ai_recommendation(current_user, dispute_id, payload)
    return AiRecommendationResource.model_validate(rec)
