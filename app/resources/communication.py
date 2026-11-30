"""DTOs de sortie — Cotisations collectives, salubrité, annonces, litiges."""
import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict

from app.models.enums import (
    Channel,
    ContributionPaymentStatus,
    ContributionStatus,
    DisputeObjectType,
    DisputeStatus,
    TurnStatus,
    Urgency,
)


# ==============================================================================
# Cotisations
# ==============================================================================

class ContributionPaymentResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    contribution_id: uuid.UUID
    unit_id: uuid.UUID
    user_id: uuid.UUID | None
    amount: Decimal
    status: ContributionPaymentStatus
    paid_at: datetime | None
    payment_method: str | None


class ContributionResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    house_id: uuid.UUID
    created_by: uuid.UUID
    title: str
    description: str | None
    amount_per_unit: Decimal
    due_date: date
    justificatif_url: str | None
    status: ContributionStatus
    created_at: datetime
    payments: list[ContributionPaymentResource] = []


# ==============================================================================
# Salubrité
# ==============================================================================

class CleaningTurnResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    cleaning_schedule_id: uuid.UUID
    unit_id: uuid.UUID
    scheduled_date: date
    status: TurnStatus
    photo_url: str | None
    completed_by_user_id: uuid.UUID | None
    completed_at: datetime | None


class CleaningScheduleResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    house_id: uuid.UUID
    frequency: str
    spaces: list[Any]
    created_at: datetime
    turns: list[CleaningTurnResource] = []


# ==============================================================================
# Annonces & Notifications
# ==============================================================================

class AnnouncementResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    house_id: uuid.UUID
    author_id: uuid.UUID
    title: str
    content: str
    urgency: Urgency
    channels: list[Any]
    created_at: datetime


class NotificationPreferenceResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    event_type: str
    channel: Channel
    enabled: bool


# ==============================================================================
# Litiges & IA
# ==============================================================================

class DisputeMessageResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    dispute_id: uuid.UUID
    author_id: uuid.UUID
    message: str
    attachment_url: str | None
    created_at: datetime


class DisputeResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    related_object_type: DisputeObjectType
    related_object_id: uuid.UUID
    opened_by_user_id: uuid.UUID
    against_user_id: uuid.UUID
    reason: str
    evidence_url: str
    status: DisputeStatus
    resolved_at: datetime | None
    created_at: datetime
    messages: list[DisputeMessageResource] = []


class AiRecommendationResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    dispute_id: uuid.UUID
    requested_by_user_id: uuid.UUID
    content: str
    based_on: dict[str, Any]
    generated_at: datetime
