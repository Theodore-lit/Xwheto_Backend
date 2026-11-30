"""DTOs de sortie — Relevés d'index et factures."""
import uuid
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.models.enums import MeterType, ReadingStatus


class MeterReadingResource(BaseModel):
    """Représentation publique d'un relevé de compteur."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    unit_id: uuid.UUID
    lease_id: uuid.UUID
    type: MeterType
    value: Decimal
    photo_url: str
    ocr_value: Decimal | None
    ocr_confidence: Decimal | None
    submitted_by_user_id: uuid.UUID
    status: ReadingStatus
    validated_by_user_id: uuid.UUID | None
    validated_at: datetime | None
    client_request_id: uuid.UUID | None
    created_at: datetime


class InvoiceResource(BaseModel):
    """Représentation publique d'une facture générée."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    meter_reading_id: uuid.UUID
    unit_id: uuid.UUID
    lease_id: uuid.UUID
    amount: Decimal
    period_start: date
    period_end: date
    pdf_url: str | None
    generated_at: datetime
