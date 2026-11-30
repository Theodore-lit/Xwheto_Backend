"""Endpoints API v1 — Cotisations collectives."""
import uuid

from fastapi import APIRouter, Depends, status

from app.api.v1.dependencies import get_contribution_service, get_current_user
from app.models.user import User
from app.requests.communication import CreateContributionRequest, PayContributionRequest
from app.resources.communication import (
    ContributionPaymentResource,
    ContributionResource,
)
from app.services.contribution_service import ContributionService

router = APIRouter()


@router.post(
    "",
    response_model=ContributionResource,
    status_code=status.HTTP_201_CREATED,
    summary="Créer une cotisation collective",
    description="Crée une cotisation dans une maison avec division/répartition automatique par unité.",
)
async def create_contribution(
    payload: CreateContributionRequest,
    current_user: User = Depends(get_current_user),
    service: ContributionService = Depends(get_contribution_service),
) -> ContributionResource:
    contribution = await service.create_contribution(current_user, payload)
    return ContributionResource.model_validate(contribution)


@router.get(
    "/houses/{house_id}",
    response_model=list[ContributionResource],
    summary="Lister les cotisations d'une maison",
    description="Récupère toutes les cotisations ouvertes ou clôturées d'une maison.",
)
async def list_house_contributions(
    house_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    service: ContributionService = Depends(get_contribution_service),
) -> list[ContributionResource]:
    contributions = await service.get_contributions_for_house(house_id)
    return [ContributionResource.model_validate(c) for c in contributions]


@router.post(
    "/payments/{payment_id}/pay",
    response_model=ContributionPaymentResource,
    summary="Régler une cotisation",
    description="Enregistre le paiement d'une part de cotisation pour une unité.",
)
async def pay_contribution(
    payment_id: uuid.UUID,
    payload: PayContributionRequest,
    current_user: User = Depends(get_current_user),
    service: ContributionService = Depends(get_contribution_service),
) -> ContributionPaymentResource:
    payment = await service.pay_contribution(current_user, payment_id, payload)
    return ContributionPaymentResource.model_validate(payment)
