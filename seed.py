#!/usr/bin/env python3
"""Script CLI pour exécuter les seeders de la base de données.

Usage:
    python seed.py                # Exécute tous les seeders
    python seed.py ---help         # Affiche l'aide
"""
import asyncio
import logging
import sys
from pathlib import Path

# Ajouter le répertoire parent au path pour les imports
sys.path.insert(0, str(Path(__file__).parent))

from app.seeders.run_seeders import run_all_seeders


def setup_logging() -> None:
    """Configure le logging."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout),
        ],
    )


async def main() -> None:
    """Point d'entrée du script."""
    setup_logging()
    logger = logging.getLogger("xweto.seed")

    try:
        logger.info("🚀 Xwétô Database Seeding")
        logger.info("-" * 50)
        await run_all_seeders()
        logger.info("-" * 50)
        logger.info("[OK] Seeding réussi !")
        sys.exit(0)
    except KeyboardInterrupt:
        logger.info("\n⚠️  Seeding interrompu par l'utilisateur")
        sys.exit(1)
    except Exception as exc:
        logger.error(f"\n[ERROR] Erreur fatale: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        import traceback
        logger = logging.getLogger("xweto.seed")
        logger.error(f"Erreur: {exc}")
        traceback.print_exc()
        print("\n⚠️  ATTENTION:")
        print("=" * 70)
        print("Assurez-vous que:")
        print("1. PostgreSQL est en cours d'exécution")
        print("2. La base de données 'xweto_db' existe (createdb xweto_db)")
        print("3. Les migrations ont été appliquées (alembic upgrade head)")
        print("4. Votre .env a la bonne DATABASE_URL")
        print("=" * 70)
        sys.exit(1)
