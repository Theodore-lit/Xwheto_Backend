"""Script principal pour exécuter tous les seeders."""
import asyncio
import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal
from app.seeders.user_seeder import UserSeeder
from app.seeders.house_seeder import HouseSeeder
from app.seeders.entity_role_seeder import EntityRoleSeeder
from app.seeders.lease_seeder import LeaseSeeder
from app.seeders.payment_seeder import PaymentSeeder
from app.seeders.contribution_seeder import ContributionSeeder
from app.seeders.meter_reading_seeder import MeterReadingSeeder
from app.seeders.communication_seeder import CommunicationSeeder
from app.seeders.social_seeder import SocialSeeder
from app.seeders.subscription_seeder import SubscriptionSeeder

logger = logging.getLogger("xweto.seeders")


async def run_all_seeders() -> None:
    """Exécute tous les seeders dans l'ordre correct."""
    async with AsyncSessionLocal() as session:
        try:
            logger.info("🌱 Démarrage du seeding de la base de données...")

            # Ordre d'exécution important (dépendances)
            seeders = [
                (UserSeeder(session), "Utilisateurs"),
                (HouseSeeder(session), "Maisons et unités"),
                (EntityRoleSeeder(session), "Rôles contextuels"),
                (LeaseSeeder(session), "Bails"),
                (PaymentSeeder(session), "Paiements et portefeuilles"),
                (ContributionSeeder(session), "Cotisations et nettoyage"),
                (MeterReadingSeeder(session), "Relevés de compteurs"),
                (CommunicationSeeder(session), "Annonces et notifications"),
                (SocialSeeder(session), "Posts et réactions sociales"),
                (SubscriptionSeeder(session), "Abonnements"),
            ]

            for seeder, name in seeders:
                try:
                    logger.info(f"📝 Seeding {name}...")
                    await seeder.seed()
                except Exception as exc:
                    logger.error(f"[ERROR] Erreur lors du seeding de {name}: {exc}", exc_info=True)
                    raise

            logger.info("[OK] Seeding terminé avec succès !")

        except Exception as exc:
            logger.error(f"[ERROR] Seeding échoué: {exc}", exc_info=True)
            await session.rollback()
            raise


async def main() -> None:
    """Point d'entrée."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    await run_all_seeders()


if __name__ == "__main__":
    asyncio.run(main())
