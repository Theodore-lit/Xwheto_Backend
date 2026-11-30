"""DTOs d'entrée — Baux, signatures, renouvellements et préavis."""
from datetime import date

from pydantic import BaseModel, Field, field_validator
from typing import Annotated


# ==============================================================================
# Signature de bail
# ==============================================================================

class SignLeaseRequest(BaseModel):
    """Payload de signature électronique d'un bail."""

    signature_data: Annotated[str, Field(min_length=10, description="Image de signature en base64 ou hash du document")]
    ip_address: Annotated[str | None, Field(max_length=64, default=None)]


# ==============================================================================
# Renouvellement de bail
# ==============================================================================

class RenewLeaseRequest(BaseModel):
    """Payload de demande de renouvellement de bail."""

    new_end_date: date | None = Field(
        default=None,
        description="Nouvelle date de fin souhaitée. None = bail à durée indéterminée."
    )

    @field_validator("new_end_date", mode="after")
    @classmethod
    def end_date_in_future(cls, v: date | None) -> date | None:
        if v is not None and v <= date.today():
            raise ValueError("La nouvelle date de fin doit être dans le futur.")
        return v


# ==============================================================================
# Préavis de départ
# ==============================================================================

class DepartureNoticeRequest(BaseModel):
    """Payload d'émission d'un préavis de départ."""

    effective_date: date = Field(description="Date d'effet souhaitée (vérifiée en service)")
    reason: Annotated[str | None, Field(max_length=1000, default=None)]

    @field_validator("effective_date", mode="after")
    @classmethod
    def effective_date_in_future(cls, v: date) -> date:
        if v <= date.today():
            raise ValueError("La date d'effet du préavis doit être dans le futur.")
        return v
