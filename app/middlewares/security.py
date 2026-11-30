"""Middleware d'en-têtes de sécurité HTTP (Recommandations OWASP)."""
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

from app.core.config import settings


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Injecte les en-têtes de sécurité indispensables pour protéger l'API."""

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        response = await call_next(request)

        # Protection contre le reniflage de type MIME (MIME-sniffing)
        response.headers["X-Content-Type-Options"] = "nosniff"

        # Protection contre le Clickjacking (interdiction de frame/iframe)
        response.headers["X-Frame-Options"] = "DENY"

        # Protection XSS basique
        response.headers["X-XSS-Protection"] = "1; mode=block"

        # Politique de référence stricte
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        # Permissions Policy limitant l'accès aux capteurs non autorisés
        response.headers["Permissions-Policy"] = "accelerometer=(), camera=(self), microphone=()"

        # HSTS forcé en production ou si la connexion est sécurisée
        if request.url.scheme == "https" or settings.ENVIRONMENT == "production":
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains; preload"

        return response
