"""Endpoints HTTP d'authentification et de gestion de compte pour Xwétô."""
from typing import Any

from fastapi import APIRouter, Depends, status

from app.api.v1.dependencies import get_auth_service, get_current_user
from app.models.user import User
from app.requests.auth import (
    LoginRequest,
    RefreshTokenRequest,
    RegisterRequest,
    RequestOtpRequest,
    VerifyOtpRequest,
)
from app.resources.auth import OtpSentResource, TokenResource
from app.resources.user import UserResource, to_user_resource
from app.services.auth_service import AuthService

router = APIRouter()


@router.post(
    "/register",
    response_model=TokenResource,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un compte utilisateur",
    description="Inscrit un nouvel utilisateur (téléphone ou email obligatoire) et retourne les jetons d'accès.",
)
async def register(
    req: RegisterRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> TokenResource:
    user, tokens = await auth_service.register(req)
    return TokenResource(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        token_type=tokens["token_type"],
        expires_in=tokens["expires_in"],
        user=to_user_resource(user),
    )


@router.post(
    "/login",
    response_model=TokenResource,
    summary="Connexion par identifiant et mot de passe",
    description="Authentifie un utilisateur par son numéro de téléphone ou son email et son mot de passe.",
)
async def login(
    req: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> TokenResource:
    user, tokens = await auth_service.login(req)
    return TokenResource(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        token_type=tokens["token_type"],
        expires_in=tokens["expires_in"],
        user=to_user_resource(user),
    )


@router.post(
    "/request-otp",
    response_model=OtpSentResource,
    summary="Demander un code OTP",
    description="Génère et expédie un code de vérification à usage unique par SMS ou Email.",
)
async def request_otp(
    req: RequestOtpRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> OtpSentResource:
    message, expires_in = await auth_service.request_otp(req)
    return OtpSentResource(
        identifier=req.identifier,
        purpose=req.purpose,
        expires_in_seconds=expires_in,
        message=message,
    )


@router.post(
    "/verify-otp",
    response_model=TokenResource,
    summary="Valider un code OTP et se connecter",
    description="Vérifie le code OTP à 6 chiffres, active le compte si nécessaire et connecte l'utilisateur.",
)
async def verify_otp(
    req: VerifyOtpRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> TokenResource:
    user, tokens = await auth_service.verify_otp(req)
    return TokenResource(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        token_type=tokens["token_type"],
        expires_in=tokens["expires_in"],
        user=to_user_resource(user),
    )


@router.post(
    "/refresh",
    summary="Rafraîchir les jetons d'accès",
    description="Permet d'obtenir un nouveau token d'accès sans ressaisir ses identifiants.",
)
async def refresh_tokens(
    req: RefreshTokenRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> dict[str, Any]:
    return await auth_service.refresh_tokens(req)


@router.get(
    "/me",
    response_model=UserResource,
    summary="Obtenir le profil de l'utilisateur connecté",
    description="Retourne les informations du profil connecté et l'ensemble de ses rôles contextuels actifs.",
)
async def get_me(
    current_user: User = Depends(get_current_user),
) -> UserResource:
    return to_user_resource(current_user)
