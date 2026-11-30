"""Middleware de limitation de débit (Rate Limiting) anti-brute force."""
from collections import defaultdict
import logging
import time

from fastapi import Request, Response, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

from app.core.config import settings

logger = logging.getLogger("xweto.middlewares.rate_limit")


class InMemoryRateLimiter:
    """Limiteur de débit en mémoire basé sur une fenêtre glissante de 60 secondes."""

    def __init__(self) -> None:
        self.requests: dict[tuple[str, str], list[float]] = defaultdict(list)
        self.last_cleanup = time.time()

    def _cleanup_old_entries(self, now: float) -> None:
        """Nettoie périodiquement les clés expirées."""
        if now - self.last_cleanup < 300:
            return
        self.last_cleanup = now
        window_start = now - 60
        keys_to_delete = []
        for key, timestamps in self.requests.items():
            valid_timestamps = [t for t in timestamps if t > window_start]
            if valid_timestamps:
                self.requests[key] = valid_timestamps
            else:
                keys_to_delete.append(key)
        for k in keys_to_delete:
            del self.requests[k]

    def is_allowed(self, client_ip: str, category: str, limit: int) -> tuple[bool, int, int]:
        now = time.time()
        self._cleanup_old_entries(now)

        window_start = now - 60
        key = (client_ip, category)
        recent_requests = [t for t in self.requests[key] if t > window_start]

        if len(recent_requests) >= limit:
            oldest_request = recent_requests[0]
            retry_after = max(1, int(60 - (now - oldest_request)))
            return False, 0, retry_after

        recent_requests.append(now)
        self.requests[key] = recent_requests
        remaining = max(0, limit - len(recent_requests))
        return True, remaining, 0


_rate_limiter = InMemoryRateLimiter()


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware vérifiant les quotas de requêtes par IP et endpoint."""

    EXCLUDED_PATHS = {"/", "/health", "/docs", "/redoc", "/openapi.json"}

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        if not settings.RATE_LIMIT_ENABLED or request.url.path in self.EXCLUDED_PATHS:
            return await call_next(request)

        client_ip = request.client.host if request.client else "127.0.0.1"
        is_auth_route = "/auth/" in request.url.path
        category = "auth" if is_auth_route else "general"
        limit = (
            settings.RATE_LIMIT_AUTH_PER_MINUTE
            if is_auth_route
            else settings.RATE_LIMIT_DEFAULT_PER_MINUTE
        )

        allowed, remaining, retry_after = _rate_limiter.is_allowed(client_ip, category, limit)

        if not allowed:
            logger.warning(
                "⛔ Rate limit dépassé pour IP %s sur %s (catégorie: %s, limite: %d/min)",
                client_ip,
                request.url.path,
                category,
                limit,
            )
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "success": False,
                    "error": {
                        "code": "RATE_LIMIT_EXCEEDED",
                        "message": (
                            "Trop de requêtes effectuées. Veuillez patienter avant de réessayer."
                            if not is_auth_route
                            else "Trop de tentatives d'authentification. Veuillez patienter pour des raisons de sécurité."
                        ),
                        "details": {
                            "retry_after_seconds": retry_after,
                            "limit_per_minute": limit,
                        },
                    },
                },
                headers={
                    "Retry-After": str(retry_after),
                    "X-RateLimit-Limit": str(limit),
                    "X-RateLimit-Remaining": "0",
                },
            )

        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(limit)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        return response
