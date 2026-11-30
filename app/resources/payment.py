"""DTOs de sortie — Paiements, portefeuilles, Xwétô-Assist, déductions, score et synchro."""
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict

from app.models.enums import DeductionStatus, PaymentMethod, PaymentStatus, TxStatus, WalletTxType, WithdrawalStatus


# ==============================================================================
# Paiements & Portefeuilles
# ==============================================================================

class PaymentResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    lease_id: uuid.UUID
    payer_user_id: uuid.UUID
    recorded_by_user_id: uuid.UUID | None
    amount: Decimal
    payment_method: PaymentMethod
    status: PaymentStatus
    fedapay_transaction_id: str | None
    receipt_pdf_url: str | None
    proof_photo_url: str | None
    paid_at: datetime | None
    created_at: datetime


class WalletTransactionResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    wallet_id: uuid.UUID
    type: WalletTxType
    amount: Decimal
    related_payment_id: uuid.UUID | None
    status: TxStatus
    created_at: datetime


class WalletResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    owner_user_id: uuid.UUID
    balance: Decimal
    currency: str
    updated_at: datetime


class WithdrawalResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    wallet_id: uuid.UUID
    requested_by_user_id: uuid.UUID
    amount: Decimal
    destination: str
    status: WithdrawalStatus
    requested_at: datetime
    processed_at: datetime | None


# ==============================================================================
# Ponctualité & Caution
# ==============================================================================

class PunctualityScoreResource(BaseModel):
    lease_id: uuid.UUID
    tenant_user_id: uuid.UUID
    score: int  # 0 à 100
    level: str  # Excellent, Bon, Moyen, En retard
    total_payments: int
    on_time_payments: int


class DepositDeductionResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    lease_id: uuid.UUID
    created_by_user_id: uuid.UUID
    label: str
    amount: Decimal
    evidence_url: str
    status: DeductionStatus
    created_at: datetime


# ==============================================================================
# Xwétô-Assist & Synchronisation
# ==============================================================================

class AiConversationResource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    message: str
    response: str
    context_type: str
    created_at: datetime


class SyncResultItem(BaseModel):
    client_request_id: uuid.UUID
    entity_type: str
    status: str  # "synced", "ignored_duplicate", "conflict_resolved"
    server_entity_id: uuid.UUID | None
    server_timestamp: datetime


class BatchSyncResource(BaseModel):
    synced_count: int
    results: list[SyncResultItem]
