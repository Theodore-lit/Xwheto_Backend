# Intégration des Seeders dans main.py

Pour exécuter automatiquement les seeders au démarrage en développement, modifier le fichier `app/main.py` :

## Option 1 : Auto-seed toujours (Recommandé pour développement)

```python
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
from app.seeders.run_seeders import run_all_seeders  # ← Ajouter cette import

logger = logging.getLogger("xweto.main")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Gestionnaire de cycle de vie de l'application."""
    logger.info("🚀 Démarrage de l'API Xwétô (%s)...", settings.ENVIRONMENT)
    
    # Exécuter les seeders en développement et test
    if settings.ENVIRONMENT in ["development", "test"]:
        try:
            logger.info("🌱 Exécution des seeders...")
            await run_all_seeders()
        except Exception as exc:
            logger.error(f"⚠️  Seeding échoué (continue): {exc}")
            # Continue même si le seeding échoue
    
    try:
        yield
    finally:
        logger.info("🛑 Arrêt de l'API Xwétô, fermeture des connexions DB...")
        await close_db()
        logger.info("✅ Connexions fermées proprement.")


# ... reste du code ...
```

## Option 2 : Auto-seed avec configuration

```python
from app.seeders.seeders_config import SeedersConfig

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Gestionnaire de cycle de vie de l'application."""
    logger.info("🚀 Démarrage de l'API Xwétô (%s)...", settings.ENVIRONMENT)
    
    # Afficher la config des seeders
    SeedersConfig.log_config()
    
    # Exécuter les seeders si configuré
    if SeedersConfig.should_auto_seed(settings.ENVIRONMENT):
        try:
            await run_all_seeders()
        except Exception as exc:
            logger.warning(f"⚠️  Seeding échoué: {exc}")
    
    try:
        yield
    finally:
        logger.info("🛑 Arrêt...")
        await close_db()
```

## Option 3 : Endpoint API de seeding (Développement seulement)

```python
@app.post("/dev/seed", tags=["Développement"])
async def dev_seed() -> dict[str, str]:
    """⚠️ ENDPOINT DE DÉVELOPPEMENT SEULEMENT
    
    Exécute les seeders manuellement.
    À protéger en production !
    """
    if settings.ENVIRONMENT == "production":
        raise HTTPException(status_code=403, detail="Non disponible en production")
    
    from app.seeders.run_seeders import run_all_seeders
    
    try:
        await run_all_seeders()
        return {"status": "success", "message": "Seeders exécutés avec succès"}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
```

## Configuration recommandée par environnement

### Development

```python
# .env
ENVIRONMENT=development

# → Les seeders s'exécutent automatiquement au démarrage
```

### Test

```python
# .env.test
ENVIRONMENT=test

# → Les seeders s'exécutent automatiquement au démarrage
```

### Production

```python
# .env.production
ENVIRONMENT=production

# → Les seeders ne s'exécutent JAMAIS automatiquement
# → Utiliser les migrations Alembic pour préparer les données
```

## Notes

- ✅ Les seeders sont idempotents : s'exécuter plusieurs fois n'est pas un problème
- ⚠️ En production, NE PAS auto-seeder pour éviter de surcharger la base
- 📝 Les seeders peuvent être exécutés manuellement avec `python seed.py` à tout moment
