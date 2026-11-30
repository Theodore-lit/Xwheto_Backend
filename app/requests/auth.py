"""Schémas Pydantic de validation des requêtes d'authentification (DTOs In)."""
from typing import Self

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

from app.models.enums import OtpPurpose


class RequestOtpRequest(BaseModel):
    """Payload pour demander l'envoi d'un code OTP."""

    model_config = ConfigDict(str_strip_whitespace=True)

    identifier: str = Field(
        ...,
        min_length=3,
        max_length=255,
        description="Numéro de téléphone (+229...) ou adresse email",
        examples=["+22997000000", "locataire@xweto.bj"],
    )
    purpose: OtpPurpose = Field(
        default=OtpPurpose.CONNEXION,
        description="Contexte de génération de l'OTP",
    )


class VerifyOtpRequest(BaseModel):
    """Payload pour valider un code OTP."""

    model_config = ConfigDict(str_strip_whitespace=True)

    identifier: str = Field(..., min_length=3, max_length=255)
    code: str = Field(..., min_length=4, max_length=8, description="Code OTP à 6 chiffres")
    purpose: OtpPurpose = Field(default=OtpPurpose.CONNEXION)


class LoginRequest(BaseModel):
    """Payload de connexion par identifiant et mot de passe."""

    model_config = ConfigDict(str_strip_whitespace=True)

    identifier: str = Field(
        ...,
        min_length=3,
        max_length=255,
        description="Téléphone ou adresse email",
    )
    password: str = Field(
        ...,
        min_length=6,
        max_length=128,
        description="Mot de passe en clair",
    )


class RefreshTokenRequest(BaseModel):
    """Payload pour rafraîchir un access token expiré."""

    model_config = ConfigDict(str_strip_whitespace=True)

    refresh_token: str = Field(..., description="Jeton JWT de rafraîchissement")


class RegisterRequest(BaseModel):
    """Payload d'inscription d'un nouvel utilisateur."""

    model_config = ConfigDict(str_strip_whitespace=True)

    full_name: str = Field(..., min_length=2, max_length=150, description="Nom complet")
    phone: str | None = Field(default=None, max_length=20, description="Téléphone au format E.164")
    email: EmailStr | None = Field(default=None, description="Adresse email valide")
    password: str = Field(..., min_length=6, max_length=128, description="Mot de passe")
    preferred_language: str = Field(default="fr", max_length=8)

    @model_validator(mode="after")
    def validate_phone_or_email(self) -> Self:
        """Garantit qu'au moins le téléphone ou l'email est renseigné."""
        if not self.phone and not self.email:
            raise ValueError("Vous devez obligatoirement fournir au moins un téléphone ou un email")
        return self


class UpdateProfileRequest(BaseModel):
    """Payload de mise à jour du profil utilisateur."""

    model_config = ConfigDict(str_strip_whitespace=True)

    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    photo_url: str | None = Field(default=None, max_length=500)
    preferred_language: str | None = Field(default=None, max_length=8)
