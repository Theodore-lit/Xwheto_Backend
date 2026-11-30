"""DTOs de sortie — Social, Abonnements, Support, Documents légaux et Paramètres."""
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict

from app.models.enums import (
    AdminRoleType,
    CertificationStatus,
    ContentType,
    LegalDocType,
    ModerationStatus,
    PostType,
    SubscriptionStatus,
    TicketStatus,
)


# ==============================================================================
# Module J — Social
# ==============================================================================

class CommentResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    post_id: uuid.UUID
    author_user_id: uuid.UUID
    content: str
    status: ModerationStatus
    created_at: datetime


class PostResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    author_user_id: uuid.UUID
    type: PostType
    house_id: uuid.UUID | None
    unit_id: uuid.UUID | None
    title: str
    description: str | None
    price: Decimal | None
    media_urls: list[Any]
    status: ModerationStatus
    created_at: datetime
    comments: list[CommentResource] = []


class CertificationResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    owner_user_id: uuid.UUID
    house_id: uuid.UUID
    status: CertificationStatus
    suggested_at: datetime
    validated_at: datetime | None


# ==============================================================================
# Module K — Abonnements & Features
# ==============================================================================

class PlanFeatureResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    plan_id: uuid.UUID
    feature_key: str
    enabled: bool


class SubscriptionPlanResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    price: Decimal
    billing_period: str
    description: str | None
    is_active: bool


class SubscriptionResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    plan_id: uuid.UUID
    status: SubscriptionStatus
    started_at: datetime
    expires_at: datetime | None


# ==============================================================================
# Module L — Support
# ==============================================================================

class SupportTicketResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    category: str
    subject: str
    description: str
    status: TicketStatus
    created_at: datetime


# ==============================================================================
# Module N — Documents Légaux & Paramètres
# ==============================================================================

class LegalDocumentResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    type: LegalDocType
    content: str
    version: int
    published_at: datetime | None


class SiteSettingResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    key: str
    value: Any
    updated_at: datetime
