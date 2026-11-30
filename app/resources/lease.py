"""DTOs de sortie — Baux, signatures, renouvellements et préavis."""
import uuid
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.models.enums import (
    InvitationStatus,
    LeaseStatus,
    NoticeStatus,
    RenewalStatus,
)


class LeaseSignatureResource(BaseModel):
    """Représentation publique d'une signature électronique."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    lease_id: uuid.UUID
    user_id: uuid.UUID
    signed_at: datetime
    ip_address: str | None


class LeaseResource(BaseModel):
    """Représentation publique d'un bail (montants snapshot, pas les valeurs de l'unité)."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    unit_id: uuid.UUID
    tenant_user_id: uuid.UUID
    previous_lease_id: uuid.UUID | None
    start_date: date
    end_date: date | None
    status: LeaseStatus
    rent_amount: Decimal
    deposit_amount: Decimal
    advance_amount: Decimal
    extra_fees: Decimal
    notice_period_days: int
    pdf_url: str | None
    created_at: datetime
    updated_at: datetime
    signatures: list[LeaseSignatureResource] = []


class InvitationResource(BaseModel):
    """Représentation publique d'une invitation à signer un bail."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    unit_id: uuid.UUID
    lease_id: uuid.UUID | None
    invited_by_user_id: uuid.UUID
    invitee_user_id: uuid.UUID | None
    invitee_phone: str | None
    invitee_email: str | None
    status: InvitationStatus
    viewed_at: datetime | None
    responded_at: datetime | None
    expires_at: datetime | None
    created_at: datetime


class DepartureNoticeResource(BaseModel):
    """Représentation publique d'un préavis de départ."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    lease_id: uuid.UUID
    initiated_by: str
    reason: str | None
    notice_date: date
    effective_date: date
    status: NoticeStatus


class RenewalRequestResource(BaseModel):
    """Représentation publique d'une demande de renouvellement."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    lease_id: uuid.UUID
    requested_by_user_id: uuid.UUID
    requested_at: datetime
    status: RenewalStatus
    new_end_date: date | None
    confirmed_at: datetime | None
