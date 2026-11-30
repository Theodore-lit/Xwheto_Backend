"""DTOs d'entrée — Relevés de compteurs (saisie d'index et validation croisée)."""
import uuid
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, Field

from app.models.enums import MeterType


class SubmitMeterReadingRequest(BaseModel):
    """Payload de soumission d'un relevé d'index.

    client_request_id permet l'idempotence en mode hors-ligne :
    si le mobile envoie deux fois le même UUID, le serveur retourne
    le relevé déjà créé sans doublon.
    """

    lease_id: uuid.UUID
    type: MeterType
    value: Annotated[Decimal, Field(gt=0, decimal_places=2)]
    photo_url: Annotated[str, Field(min_length=1, max_length=500)]
    client_request_id: uuid.UUID | None = Field(
        default=None,
        description="UUID généré par le mobile pour garantir l'idempotence hors-ligne."
    )


class ReviewMeterReadingRequest(BaseModel):
    """Payload de validation (approbation ou contestation) d'un relevé.

    Seule la partie adverse peut valider — la vérification croisée est
    assurée en service (validated_by_user_id != submitted_by_user_id).
    """

    action: Literal["approuver", "contester"]
    comment: Annotated[str | None, Field(max_length=1000, default=None)]
