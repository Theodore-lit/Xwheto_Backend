"""DTOs d'entrée — Maisons et unités (validation Pydantic v2)."""
import uuid
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field, HttpUrl, field_validator, model_validator

from app.models.enums import UnitType


# ==============================================================================
# Maison
# ==============================================================================

class CreateHouseRequest(BaseModel):
    """Payload de création d'une maison."""

    name: Annotated[str, Field(min_length=2, max_length=150)]
    address: Annotated[str, Field(min_length=5, max_length=300)]
    city: Annotated[str | None, Field(max_length=100, default=None)]
    photo_url: Annotated[str | None, Field(max_length=500, default=None)]


class UpdateHouseRequest(BaseModel):
    """Payload de mise à jour d'une maison (tous les champs optionnels)."""

    name: Annotated[str | None, Field(min_length=2, max_length=150, default=None)]
    address: Annotated[str | None, Field(min_length=5, max_length=300, default=None)]
    city: Annotated[str | None, Field(max_length=100, default=None)]
    photo_url: Annotated[str | None, Field(max_length=500, default=None)]

    @model_validator(mode="after")
    def at_least_one_field(self) -> "UpdateHouseRequest":
        values = (self.name, self.address, self.city, self.photo_url)
        if all(v is None for v in values):
            raise ValueError("Au moins un champ doit être fourni pour la mise à jour.")
        return self


# ==============================================================================
# Unité
# ==============================================================================

class CreateUnitRequest(BaseModel):
    """Payload de création d'une unité dans une maison."""

    type: UnitType
    label: Annotated[str, Field(min_length=1, max_length=100)]
    rent_amount: Annotated[Decimal, Field(gt=0, decimal_places=2)]
    deposit_amount: Annotated[Decimal, Field(ge=0, decimal_places=2, default=Decimal("0"))]
    advance_amount: Annotated[Decimal, Field(ge=0, decimal_places=2, default=Decimal("0"))]
    extra_fees: Annotated[Decimal, Field(ge=0, decimal_places=2, default=Decimal("0"))]
    notice_period_days: Annotated[int, Field(ge=0, le=365, default=30)]


class UpdateUnitRequest(BaseModel):
    """Payload de mise à jour d'une unité (tous les champs optionnels)."""

    label: Annotated[str | None, Field(min_length=1, max_length=100, default=None)]
    rent_amount: Annotated[Decimal | None, Field(gt=0, decimal_places=2, default=None)]
    deposit_amount: Annotated[Decimal | None, Field(ge=0, decimal_places=2, default=None)]
    advance_amount: Annotated[Decimal | None, Field(ge=0, decimal_places=2, default=None)]
    extra_fees: Annotated[Decimal | None, Field(ge=0, decimal_places=2, default=None)]
    notice_period_days: Annotated[int | None, Field(ge=0, le=365, default=None)]

    @model_validator(mode="after")
    def at_least_one_field(self) -> "UpdateUnitRequest":
        values = (
            self.label, self.rent_amount, self.deposit_amount,
            self.advance_amount, self.extra_fees, self.notice_period_days,
        )
        if all(v is None for v in values):
            raise ValueError("Au moins un champ doit être fourni pour la mise à jour.")
        return self


# ==============================================================================
# Invitation de locataire
# ==============================================================================

class InviteTenantRequest(BaseModel):
    """Payload pour inviter un locataire sur une unité.

    Au moins un moyen d'identification doit être fourni
    (user_id existant OU téléphone OU email).
    """

    invitee_user_id: uuid.UUID | None = None
    invitee_phone: Annotated[str | None, Field(max_length=20, pattern=r"^\+?\d{7,20}$")] = None
    invitee_email: Annotated[str | None, Field(max_length=255)] = None

    @model_validator(mode="after")
    def at_least_one_invitee(self) -> "InviteTenantRequest":
        if not any([self.invitee_user_id, self.invitee_phone, self.invitee_email]):
            raise ValueError(
                "Au moins un identifiant de locataire est requis "
                "(user_id, téléphone ou email)."
            )
        return self
