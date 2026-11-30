"""DTOs d'entrée — Paiements, retraits, Xwétô-Assist, déductions de caution et synchro."""
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Annotated, Any, Literal

from pydantic import BaseModel, Field

from app.models.enums import PaymentMethod


# ==============================================================================
# Paiements & Retraits (Module I)
# ==============================================================================

class InitializePaymentRequest(BaseModel):
    """Initialisation d'un paiement de loyer en ligne (Fedapay)."""

    lease_id: uuid.UUID
    amount: Annotated[Decimal, Field(gt=0, decimal_places=2)]
    callback_url: Annotated[str | None, Field(default=None, max_length=500)]


class RecordCashPaymentRequest(BaseModel):
    """Enregistrement manuel d'un paiement cash par le bailleur / manager."""

    lease_id: uuid.UUID
    payer_user_id: uuid.UUID
    amount: Annotated[Decimal, Field(gt=0, decimal_places=2)]
    proof_photo_url: Annotated[str | None, Field(default=None, max_length=500)]


class RequestWithdrawalRequest(BaseModel):
    """Demande de retrait du solde du portefeuille vers Mobile Money."""

    amount: Annotated[Decimal, Field(gt=0, decimal_places=2)]
    destination: Annotated[str, Field(min_length=8, max_length=50, description="Numéro Mobile Money (MTN, Moov, etc.)")]


# ==============================================================================
# Déductions de caution (Module L)
# ==============================================================================

class ProposeDepositDeductionRequest(BaseModel):
    """Proposition d'une déduction sur caution avec justificatif obligatoire."""

    lease_id: uuid.UUID
    label: Annotated[str, Field(min_length=3, max_length=200)]
    amount: Annotated[Decimal, Field(gt=0, decimal_places=2)]
    evidence_url: Annotated[str, Field(min_length=5, max_length=500)]


class ReviewDepositDeductionRequest(BaseModel):
    """Action du locataire sur une proposition de déduction."""

    action: Literal["valider", "contester"]


# ==============================================================================
# Xwétô-Assist (Module H)
# ==============================================================================

class AskAiRequest(BaseModel):
    """Question posée à l'assistant IA Xwétô-Assist."""

    message: Annotated[str, Field(min_length=2)]
    context_type: Annotated[str, Field(default="situation", max_length=30, description="situation | usage_app")]


# ==============================================================================
# Synchronisation par lot (Module M)
# ==============================================================================

class SyncItemRequest(BaseModel):
    """Élément individuel synchronisé depuis le mobile."""

    client_request_id: uuid.UUID
    entity_type: Annotated[str, Field(max_length=50)]  # ex: MeterReading, CleaningTurn
    client_timestamp: datetime
    payload: dict[str, Any]


class BatchSyncRequest(BaseModel):
    """Lot d'actions effectuées hors-ligne à répercuter sur le serveur."""

    items: list[SyncItemRequest] = Field(default_factory=list)
