"""Gestion centralisée des exceptions métier et handlers HTTP pour FastAPI.

Fournit une hiérarchie d'exceptions typées et un format uniforme de réponse
d'erreur JSON pour le frontend mobile et web :
{
    "success": false,
    "error": {
        "code": "CODE_ERREUR",
        "message": "Message explicatif",
        "details": { ... }
    }
}
"""
import logging
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger("xweto.exceptions")


# ==============================================================================
# Hiérarchie des Exceptions Métier
# ==============================================================================

class XwetoException(Exception):
    """Exception racine de l'application Xwétô."""

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code: str = "INTERNAL_SERVER_ERROR"
    message: str = "Une erreur inattendue est survenue"

    def __init__(
        self,
        message: str | None = None,
        error_code: str | None = None,
        status_code: int | None = None,
        details: Any = None,
    ):
        super().__init__(message or self.message)
        if message:
            self.message = message
        if error_code:
            self.error_code = error_code
        if status_code:
            self.status_code = status_code
        self.details = details

    def to_dict(self) -> dict[str, Any]:
        """Convertit l'exception en payload JSON standardisé."""
        data: dict[str, Any] = {
            "success": False,
            "error": {
                "code": self.error_code,
                "message": self.message,
            },
        }
        if self.details is not None:
            data["error"]["details"] = self.details
        return data


# ------------------------------------------------------------------------------
# Authentification et Sécurité (401, 403)
# ------------------------------------------------------------------------------

class AuthenticationError(XwetoException):
    """Échec d'authentification."""

    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "AUTHENTICATION_FAILED"
    message = "Authentification requise"


class InvalidCredentialsError(AuthenticationError):
    """Identifiants fournis invalides (téléphone/email ou mot de passe)."""

    error_code = "INVALID_CREDENTIALS"
    message = "Identifiant ou mot de passe incorrect"


class InvalidTokenError(AuthenticationError):
    """Jeton JWT invalide, corrompu ou falsifié."""

    error_code = "INVALID_TOKEN"
    message = "Jeton d'authentification invalide"


class TokenExpiredError(AuthenticationError):
    """Jeton JWT ayant dépassé sa date de validité."""

    error_code = "TOKEN_EXPIRED"
    message = "Le jeton d'authentification a expiré"


class PermissionDeniedError(XwetoException):
    """Droits insuffisants pour effectuer cette action."""

    status_code = status.HTTP_403_FORBIDDEN
    error_code = "PERMISSION_DENIED"
    message = "Vous n'avez pas l'autorisation d'effectuer cette action"


class ContextRoleRequiredError(PermissionDeniedError):
    """Rôle contextuel requis non satisfait sur l'entité visée."""

    error_code = "CONTEXT_ROLE_REQUIRED"
    message = "Vous ne possédez pas le rôle contextuel requis pour cette entité"


# ------------------------------------------------------------------------------
# Ressources et Entités (404, 409)
# ------------------------------------------------------------------------------

class NotFoundError(XwetoException):
    """Ressource introuvable."""

    status_code = status.HTTP_404_NOT_FOUND
    error_code = "NOT_FOUND"
    message = "Ressource introuvable"


class UserNotFoundError(NotFoundError):
    """Utilisateur introuvable."""

    error_code = "USER_NOT_FOUND"
    message = "Utilisateur introuvable"


class EntityNotFoundError(NotFoundError):
    """Maison, unité ou entité introuvable."""

    error_code = "ENTITY_NOT_FOUND"
    message = "L'entité spécifiée est introuvable"


class DuplicateResourceError(XwetoException):
    """Conflit : ressource déjà existante (téléphone, email, etc.)."""

    status_code = status.HTTP_409_CONFLICT
    error_code = "DUPLICATE_RESOURCE"
    message = "Une ressource avec ces identifiants existe déjà"


class ResourceConflictError(XwetoException):
    """Conflit d'état général sur une ressource."""

    status_code = status.HTTP_409_CONFLICT
    error_code = "RESOURCE_CONFLICT"
    message = "L'opération crée un conflit avec l'état actuel de la ressource"


# Alias pour la cohérence
ConflictError = ResourceConflictError


# Constante HTTP 422 standard (compatible avec toutes les versions de Starlette sans avertissement)
HTTP_422_UNPROCESSABLE = 422


# ------------------------------------------------------------------------------
# Logique Métier Xwétô (400, 422, 429, 502)
# ------------------------------------------------------------------------------

class ValidationError(XwetoException):
    """Erreur de validation des données transmises."""

    status_code = HTTP_422_UNPROCESSABLE
    error_code = "VALIDATION_ERROR"
    message = "Les données fournies sont invalides"


class InvalidOtpError(XwetoException):
    """Code OTP incorrect ou expiré."""

    status_code = status.HTTP_400_BAD_REQUEST
    error_code = "INVALID_OTP"
    message = "Code OTP incorrect ou expiré"


class OtpAttemptsExceededError(XwetoException):
    """Dépassement du quota de tentatives pour un OTP."""

    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    error_code = "OTP_ATTEMPTS_EXCEEDED"
    message = "Nombre maximal de tentatives dépassé. Veuillez demander un nouveau code."


class LeaseStateError(XwetoException):
    """Action incompatible avec l'état actuel du bail."""

    status_code = status.HTTP_400_BAD_REQUEST
    error_code = "INVALID_LEASE_STATE"
    message = "L'action demandée est incompatible avec l'état du bail"


class MeterReadingConflictError(XwetoException):
    """Conflit ou désaccord lors de la validation croisée d'un compteur."""

    status_code = status.HTTP_409_CONFLICT
    error_code = "METER_READING_CONFLICT"
    message = "Un désaccord de validation croisée empêche la clôture du relevé"


class InsufficientWalletBalanceError(XwetoException):
    """Solde de portefeuille insuffisant pour effectuer un retrait."""

    status_code = status.HTTP_400_BAD_REQUEST
    error_code = "INSUFFICIENT_WALLET_BALANCE"
    message = "Le solde disponible dans votre portefeuille est insuffisant"


class PaymentGatewayError(XwetoException):
    """Erreur de communication ou de traitement avec Fedapay."""

    status_code = status.HTTP_502_BAD_GATEWAY
    error_code = "PAYMENT_GATEWAY_ERROR"
    message = "Erreur lors de la communication avec la passerelle de paiement"


# ==============================================================================
# Enregistrement des Handlers FastAPI
# ==============================================================================

def register_exception_handlers(app: FastAPI) -> None:
    """Attache tous les gestionnaires d'exceptions à l'application FastAPI."""

    @app.exception_handler(XwetoException)
    async def handle_xweto_exception(request: Request, exc: XwetoException) -> JSONResponse:
        headers = {}
        if isinstance(exc, AuthenticationError):
            headers["WWW-Authenticate"] = "Bearer"
        return JSONResponse(
            status_code=exc.status_code,
            content=exc.to_dict(),
            headers=headers,
        )

    @app.exception_handler(RequestValidationError)
    async def handle_pydantic_validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        errors = []
        for err in exc.errors():
            loc = " -> ".join(str(item) for item in err.get("loc", []))
            errors.append({
                "field": loc,
                "message": err.get("msg"),
                "type": err.get("type"),
            })
        return JSONResponse(
            status_code=HTTP_422_UNPROCESSABLE,
            content={
                "success": False,
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Erreur de validation des champs de la requête",
                    "details": errors,
                },
            },
        )

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_exception(
        request: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        headers = exc.headers or {}
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "error": {
                    "code": f"HTTP_{exc.status_code}",
                    "message": exc.detail or "Erreur HTTP",
                },
            },
            headers=headers,
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_exception(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Erreur serveur non gérée sur %s %s : %s", request.method, request.url, exc)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "error": {
                    "code": "INTERNAL_SERVER_ERROR",
                    "message": "Une erreur inattendue est survenue sur le serveur",
                },
            },
        )
