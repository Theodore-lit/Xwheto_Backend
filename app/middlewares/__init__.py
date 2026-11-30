"""Package middlewares pour l'application Xwétô.

Centralise et ordonne l'exécution de tous les middlewares HTTP :
1. CORS (externe, pour couvrir toutes les requêtes y compris OPTIONS et 500)
2. GZip (compression des réponses volumineuses)
3. SecurityHeaders (OWASP)
4. RequestTracing (ID unique X-Request-ID et durée X-Process-Time)
5. RateLimit (contrôle des abus et force brute)
"""
from fastapi import FastAPI
from starlette.middleware.gzip import GZipMiddleware

from app.middlewares.cors import setup_cors
from app.middlewares.rate_limit import RateLimitMiddleware
from app.middlewares.security import SecurityHeadersMiddleware
from app.middlewares.tracing import RequestTracingMiddleware

__all__ = [
    "setup_middlewares",
    "RequestTracingMiddleware",
    "SecurityHeadersMiddleware",
    "RateLimitMiddleware",
    "setup_cors",
]


def setup_middlewares(app: FastAPI) -> None:
    """Enregistre l'ensemble des middlewares sur l'application FastAPI.

    Rappel sur l'ordre dans Starlette :
    Le dernier middleware ajouté est le premier exécuté sur la requête entrante.
    """
    # 5. Rate Limiting (filtrage des requêtes abusives)
    app.add_middleware(RateLimitMiddleware)

    # 4. Traçage & Performance (X-Request-ID, X-Process-Time)
    app.add_middleware(RequestTracingMiddleware)

    # 3. En-têtes de sécurité OWASP
    app.add_middleware(SecurityHeadersMiddleware)

    # 2. Compression GZip (> 1000 octets)
    app.add_middleware(GZipMiddleware, minimum_size=1000)

    # 1. CORS (couche externe pour autoriser toutes les origines front-end)
    setup_cors(app)
