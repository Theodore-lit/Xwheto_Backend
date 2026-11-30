"""DTOs d'entrée — Social, Abonnements, Support, Documents légaux et Paramètres du site."""
import uuid
from decimal import Decimal
from typing import Annotated, Any

from pydantic import BaseModel, Field

from app.models.enums import ContentType, LegalDocType, ModerationStatus, PostType


# ==============================================================================
# Module J — Social, Modération & Certification
# ==============================================================================

class CreatePostRequest(BaseModel):
    """Création d'un post (annonce, article, etc.)."""

    type: PostType = PostType.ANNONCE
    house_id: uuid.UUID | None = None
    unit_id: uuid.UUID | None = None
    title: Annotated[str, Field(min_length=3, max_length=200)]
    description: Annotated[str | None, Field(default=None)]
    price: Annotated[Decimal | None, Field(default=None, ge=0)]
    media_urls: list[str] = Field(default_factory=list)


class AddCommentRequest(BaseModel):
    """Commentaire sur un post."""

    content: Annotated[str, Field(min_length=1)]


class ModerateContentRequest(BaseModel):
    """Décision de modération admin."""

    content_type: ContentType
    content_id: uuid.UUID
    decision: ModerationStatus
    reason: Annotated[str | None, Field(default=None, max_length=500)]


class SuggestCertificationRequest(BaseModel):
    """Demande de certification pour une maison donnée."""

    house_id: uuid.UUID


# ==============================================================================
# Module K — Abonnements
# ==============================================================================

class SubscribePlanRequest(BaseModel):
    """Souscription à un plan d'abonnement."""

    plan_id: uuid.UUID


# ==============================================================================
# Module L — Support
# ==============================================================================

class CreateSupportTicketRequest(BaseModel):
    """Ouverture d'un ticket de support."""

    category: Annotated[str, Field(min_length=2, max_length=50)]
    subject: Annotated[str, Field(min_length=3, max_length=200)]
    description: Annotated[str, Field(min_length=10)]


# ==============================================================================
# Module N — Documents Légaux & Paramètres du site
# ==============================================================================

class CreateLegalDocumentRequest(BaseModel):
    """Création / publication d'une nouvelle version de document légal (CGU / PC)."""

    type: LegalDocType
    content: Annotated[str, Field(min_length=10, description="Contenu au format Markdown")]
    publish_now: bool = True


class UpdateSiteSettingRequest(BaseModel):
    """Création ou mise à jour d'un paramètre de site."""

    key: Annotated[str, Field(min_length=2, max_length=100)]
    value: Any
