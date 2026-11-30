"""DTOs d'entrée — Cotisations collectives, salubrité, annonces, litiges."""
import uuid
from datetime import date
from decimal import Decimal
from typing import Annotated, Any

from pydantic import BaseModel, Field

from app.models.enums import Channel, DisputeObjectType, DisputeStatus, Urgency


# ==============================================================================
# Module E — Cotisations
# ==============================================================================

class CreateContributionRequest(BaseModel):
    """Création d'une cotisation collective dans une maison."""

    house_id: uuid.UUID
    title: Annotated[str, Field(min_length=2, max_length=200)]
    description: Annotated[str | None, Field(default=None, max_length=1000)]
    amount_per_unit: Annotated[Decimal, Field(gt=0, decimal_places=2)]
    due_date: date
    justificatif_url: Annotated[str | None, Field(default=None, max_length=500)]


class PayContributionRequest(BaseModel):
    """Enregistrement du paiement d'une cotisation."""

    payment_method: Annotated[str, Field(default="cash", max_length=30)]


# ==============================================================================
# Module F — Salubrité
# ==============================================================================

class CreateCleaningScheduleRequest(BaseModel):
    """Création ou mise à jour du planning de salubrité."""

    house_id: uuid.UUID
    frequency: Annotated[str, Field(default="hebdomadaire", max_length=30)]
    spaces: list[str] = Field(default_factory=list)
    start_date: date = Field(default_factory=date.today)
    rotation_unit_ids: list[uuid.UUID] = Field(
        default_factory=list,
        description="Liste ordonnée des unités participant au tour de rôle.",
    )


class CompleteCleaningTurnRequest(BaseModel):
    """Validation de l'exécution d'un tour de salubrité."""

    photo_url: Annotated[str | None, Field(default=None, max_length=500)]


# ==============================================================================
# Module G — Annonces & Notifications
# ==============================================================================

class CreateAnnouncementRequest(BaseModel):
    """Création d'une annonce."""

    house_id: uuid.UUID
    title: Annotated[str, Field(min_length=3, max_length=200)]
    content: Annotated[str, Field(min_length=5)]
    urgency: Urgency = Urgency.NORMAL
    channels: list[Channel] = Field(default_factory=lambda: [Channel.PUSH])


class UpdateNotificationPreferenceRequest(BaseModel):
    """Mise à jour des préférences de notification."""

    event_type: Annotated[str, Field(max_length=50)]
    channel: Channel
    enabled: bool


# ==============================================================================
# Module G — Litiges & IA
# ==============================================================================

class OpenDisputeRequest(BaseModel):
    """Ouverture d'un litige."""

    related_object_type: DisputeObjectType
    related_object_id: uuid.UUID
    against_user_id: uuid.UUID
    reason: Annotated[str, Field(min_length=10)]
    evidence_url: Annotated[str, Field(min_length=5, max_length=500)]


class SendDisputeMessageRequest(BaseModel):
    """Ajout d'un message dans la discussion de litige."""

    message: Annotated[str, Field(min_length=1)]
    attachment_url: Annotated[str | None, Field(default=None, max_length=500)]


class RequestAiRecommendationRequest(BaseModel):
    """Demande de médiation / avis consultatif à Xwétô-Assist."""

    context_details: Annotated[str | None, Field(default=None, max_length=1000)]
