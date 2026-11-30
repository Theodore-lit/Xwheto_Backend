"""Configuration et helper pour les seeders."""
import logging
from typing import Optional

logger = logging.getLogger("xweto.seeders")


class SeedersConfig:
    """Configuration pour le seeding."""

    # Enable seeders au démarrage en développement
    AUTO_SEED_ON_STARTUP: bool = True

    # Environnements où activer le seeding automatique
    AUTO_SEED_ENVIRONMENTS: list[str] = ["development", "test"]

    # Verbosité
    VERBOSE: bool = True

    @classmethod
    def should_auto_seed(cls, environment: Optional[str]) -> bool:
        """Détermine si les seeders doivent s'exécuter automatiquement.

        Args:
            environment: L'environnement courant (development, test, production, etc.)

        Returns:
            True si les seeders doivent s'exécuter, False sinon
        """
        if not cls.AUTO_SEED_ON_STARTUP:
            return False

        if not environment:
            return False

        return environment in cls.AUTO_SEED_ENVIRONMENTS

    @classmethod
    def log_config(cls) -> None:
        """Affiche la configuration courante."""
        if cls.VERBOSE:
            logger.info("🔧 Seeders Configuration:")
            logger.info(f"   AUTO_SEED_ON_STARTUP: {cls.AUTO_SEED_ON_STARTUP}")
            logger.info(f"   AUTO_SEED_ENVIRONMENTS: {cls.AUTO_SEED_ENVIRONMENTS}")
