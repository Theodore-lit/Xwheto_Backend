"""Point d'entrée principal de l'API Backend Xwétô."""
from contextlib import asynccontextmanager
import logging
from typing import AsyncGenerator

from fastapi import FastAPI
from sqlalchemy import text

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.database import close_db, engine
from app.core.exceptions import register_exception_handlers
from app.middlewares import setup_middlewares

# Configuration des logs
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("xweto.main")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Gestionnaire de cycle de vie de l'application (démarrage et arrêt)."""
    logger.info("🚀 Démarrage de l'API Xwétô (%s)...", settings.ENVIRONMENT)
    try:
        yield
    finally:
        logger.info("🛑 Arrêt de l'API Xwétô, fermeture des connexions DB...")
        await close_db()
        logger.info("✅ Connexions fermées proprement.")


# Création de l'application FastAPI
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="API de gestion locative résidentielle transparente & collaborative",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# 1. Enregistrement des middlewares (CORS, GZip, Security Headers, Tracing, Rate Limiting)
setup_middlewares(app)

# 2. Enregistrement des gestionnaires d'erreurs standardisés
register_exception_handlers(app)

# 3. Inclusion des routes API v1
app.include_router(api_router, prefix=settings.API_V1_STR)


# ==============================================================================
# Endpoints de Diagnostic et Santé
# ==============================================================================

@app.get("/", tags=["Diagnostic"])
async def root() -> dict[str, str]:
    """Point d'entrée racine fournissant les métadonnées de l'API."""
    return {
        "name": settings.PROJECT_NAME,
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT,
        "status": "online",
        "docs": "/docs",
    }


@app.get("/health", tags=["Diagnostic"])
async def health_check() -> dict[str, str]:
    """Vérification de l'état de santé du service et de la connectivité DB."""
    db_status = "connected"
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except Exception as exc:
        logger.warning("Vérification DB échouée : %s", exc)
        db_status = "unreachable"

    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "database": db_status,
        "environment": settings.ENVIRONMENT,
    }
