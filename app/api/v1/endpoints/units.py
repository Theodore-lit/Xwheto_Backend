"""Endpoints API v1 — Unités."""
import uuid

from fastapi import APIRouter, Depends, status

from app.api.v1.dependencies import get_current_user, get_house_service
from app.models.user import User
from app.requests.houses import InviteTenantRequest, UpdateUnitRequest
from app.resources.house import UnitResource
from app.resources.lease import InvitationResource
from app.services.house_service import HouseService

router = APIRouter()


@router.get(
    "/{unit_id}",
    response_model=UnitResource,
    summary="Détails d'une unité",
    description="Récupère les détails d'une unité (réservé aux parties ayant un droit d'accès).",
)
async def get_unit(
    unit_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    house_service: HouseService = Depends(get_house_service),
) -> UnitResource:
    unit = await house_service.get_unit(current_user, unit_id)
    return UnitResource.model_validate(unit)


@router.put(
    "/{unit_id}",
    response_model=UnitResource,
    summary="Modifier une unité",
    description="Met à jour les caractéristiques d'une unité (réservé au propriétaire).",
)
async def update_unit(
    unit_id: uuid.UUID,
    payload: UpdateUnitRequest,
    current_user: User = Depends(get_current_user),
    house_service: HouseService = Depends(get_house_service),
) -> UnitResource:
    unit = await house_service.update_unit(current_user, unit_id, payload)
    return UnitResource.model_validate(unit)


@router.post(
    "/{unit_id}/invite",
    response_model=InvitationResource,
    status_code=status.HTTP_201_CREATED,
    summary="Inviter un locataire",
    description="Génère une invitation pour un locataire afin de signer un bail sur cette unité.",
)
async def invite_tenant(
    unit_id: uuid.UUID,
    payload: InviteTenantRequest,
    current_user: User = Depends(get_current_user),
    house_service: HouseService = Depends(get_house_service),
) -> InvitationResource:
    invitation = await house_service.invite_tenant(current_user, unit_id, payload)
    return InvitationResource.model_validate(invitation)
