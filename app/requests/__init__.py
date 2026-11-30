"""Package requests contenant les schémas de validation des requêtes HTTP (DTOs In)."""
from app.requests.auth import (
    LoginRequest,
    RefreshTokenRequest,
    RegisterRequest,
    RequestOtpRequest,
    UpdateProfileRequest,
    VerifyOtpRequest,
)

__all__ = [
    "RequestOtpRequest",
    "VerifyOtpRequest",
    "LoginRequest",
    "RefreshTokenRequest",
    "RegisterRequest",
    "UpdateProfileRequest",
]
