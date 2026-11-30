"""Endpoints API v1 — Baux, signatures, renouvellement et préavis."""
import uuid

from fastapi import APIRouter, Depends, status

from app.api.v1.dependencies import get_current_user, get_lease_service
from app.models.user import User
from app.requests.leases import (
    DepartureNoticeRequest,
    RenewLeaseRequest,
    SignLeaseRequest,
)
from app.resources.lease import (
    DepartureNoticeResource,
    LeaseResource,
    RenewalRequestResource,
)
from app.services.lease_service import LeaseService

router = APIRouter()


@router.get(
    "",
    response_model=list[LeaseResource],
    summary="Lister mes baux",
    description="Retourne les baux de l'utilisateur (en tant que locataire ou bailleur).",
)
async def list_my_leases(
    current_user: User = Depends(get_current_user),
    lease_service: LeaseService = Depends(get_lease_service),
) -> list[LeaseResource]:
    leases = await lease_service.get_my_leases(current_user)
    return [LeaseResource.model_validate(l) for l in leases]


@router.get(
    "/{lease_id}",
    response_model=LeaseResource,
    summary="Détails d'un bail",
    description="Récupère les informations complètes d'un bail et ses signatures associées.",
)
async def get_lease_details(
    lease_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    lease_service: LeaseService = Depends(get_lease_service),
) -> LeaseResource:
    lease = await lease_service.get_lease(current_user, lease_id)
    return LeaseResource.model_validate(lease)


@router.post(
    "/invitations/{token_hash}/accept",
    response_model=LeaseResource,
    status_code=status.HTTP_201_CREATED,
    summary="Accepter une invitation et générer le bail",
    description="Le locataire invité valide l'invitation, ce qui crée un bail numérique avec snapshot des montants.",
)
async def accept_invitation(
    token_hash: str,
    current_user: User = Depends(get_current_user),
    lease_service: LeaseService = Depends(get_lease_service),
) -> LeaseResource:
    lease = await lease_service.accept_invitation(token_hash, current_user)
    return LeaseResource.model_validate(lease)


@router.post(
    "/{lease_id}/sign",
    response_model=LeaseResource,
    summary="Signer un bail",
    description="Signature électronique du bail par l'une des parties. Si les deux parties ont signé, le bail devient actif.",
)
async def sign_lease(
    lease_id: uuid.UUID,
    payload: SignLeaseRequest,
    current_user: User = Depends(get_current_user),
    lease_service: LeaseService = Depends(get_lease_service),
) -> LeaseResource:
    lease = await lease_service.sign_lease(current_user, lease_id, payload)
    return LeaseResource.model_validate(lease)


@router.post(
    "/{lease_id}/renew",
    response_model=RenewalRequestResource,
    status_code=status.HTTP_201_CREATED,
    summary="Demander un renouvellement de bail",
    description="Soumet une demande de prolongation ou de renouvellement pour le bail spécifié.",
)
async def request_lease_renewal(
    lease_id: uuid.UUID,
    payload: RenewLeaseRequest,
    current_user: User = Depends(get_current_user),
    lease_service: LeaseService = Depends(get_lease_service),
) -> RenewalRequestResource:
    renewal = await lease_service.request_renewal(current_user, lease_id, payload)
    return RenewalRequestResource.model_validate(renewal)


@router.post(
    "/renewals/{renewal_id}/confirm",
    response_model=RenewalRequestResource,
    summary="Confirmer un renouvellement de bail",
    description="Le bailleur valide la demande de renouvellement soumise.",
)
async def confirm_lease_renewal(
    renewal_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    lease_service: LeaseService = Depends(get_lease_service),
) -> RenewalRequestResource:
    renewal = await lease_service.confirm_renewal(current_user, renewal_id)
    return RenewalRequestResource.model_validate(renewal)


@router.post(
    "/{lease_id}/notice",
    response_model=DepartureNoticeResource,
    status_code=status.HTTP_201_CREATED,
    summary="Émettre un préavis de départ",
    description="Dépose un préavis légal de départ (par le locataire ou le bailleur).",
)
async def submit_departure_notice(
    lease_id: uuid.UUID,
    payload: DepartureNoticeRequest,
    current_user: User = Depends(get_current_user),
    lease_service: LeaseService = Depends(get_lease_service),
) -> DepartureNoticeResource:
    notice = await lease_service.submit_departure_notice(current_user, lease_id, payload)
    return DepartureNoticeResource.model_validate(notice)
