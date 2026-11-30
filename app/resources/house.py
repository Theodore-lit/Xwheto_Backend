"""DTOs de sortie — Maisons et unités (sérialisation, masquage des champs sensibles)."""
import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.models.enums import UnitStatus, UnitType


class UnitResource(BaseModel):
    """Représentation publique d'une unité."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    house_id: uuid.UUID
    type: UnitType
    label: str
    status: UnitStatus
    rent_amount: Decimal
    deposit_amount: Decimal
    advance_amount: Decimal
    extra_fees: Decimal
    notice_period_days: int
    created_at: datetime
    updated_at: datetime


class HouseResource(BaseModel):
    """Représentation publique d'une maison (sans ses unités)."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    owner_user_id: uuid.UUID
    name: str
    address: str
    city: str | None
    photo_url: str | None
    created_at: datetime
    updated_at: datetime


class HouseWithUnitsResource(HouseResource):
    """Représentation d'une maison avec sa liste d'unités incluse."""

    units: list[UnitResource] = []
