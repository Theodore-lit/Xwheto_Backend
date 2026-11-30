"""Ressources de sérialisation des réponses d'authentification (DTOs Out)."""
from pydantic import BaseModel, ConfigDict

from app.models.enums import OtpPurpose
from app.resources.user import UserResource


class TokenResource(BaseModel):
    """Réponse d'authentification réussie avec jetons JWT et profil utilisateur."""

    model_config = ConfigDict(from_attributes=True)

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResource


class OtpSentResource(BaseModel):
    """Confirmation d'émission d'un code de vérification OTP."""

    model_config = ConfigDict(from_attributes=True)

    identifier: str
    purpose: OtpPurpose
    expires_in_seconds: int
    message: str = "Un code de confirmation vous a été envoyé"
