#!/usr/bin/env python3
"""Script pour vérifier que les seeders sont correctement configurés et fonctionnels.

Ce script :
1. Vérifie les imports
2. Vérifie la structure
3. Affiche les informations des seeders
"""
import sys
from pathlib import Path

# Ajouter le répertoire parent au path
sys.path.insert(0, str(Path(__file__).parent))


def check_imports() -> bool:
    """Vérifie que tous les imports fonctionnent."""
    print("🔍 Vérification des imports...")
    try:
        from app.seeders.base_seeder import BaseSeeder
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
        from app.seeders.run_seeders import run_all_seeders
        from app.seeders.seeders_config import SeedersConfig

        print("✅ Tous les imports sont OK")
        return True
    except ImportError as e:
        print(f"❌ Erreur d'import: {e}")
        return False


def check_seeder_structure() -> bool:
    """Vérifie la structure des seeders."""
    print("\n🔍 Vérification de la structure...")
    try:
        from app.seeders.base_seeder import BaseSeeder
        import inspect

        seeders = [
            "UserSeeder",
            "HouseSeeder",
            "EntityRoleSeeder",
            "LeaseSeeder",
            "PaymentSeeder",
            "ContributionSeeder",
            "MeterReadingSeeder",
            "CommunicationSeeder",
            "SocialSeeder",
            "SubscriptionSeeder",
        ]

        import re
        import importlib
        
        for seeder_name in seeders:
            try:
                # Convertir UserSeeder → user_seeder
                snake_case = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', seeder_name)
                snake_case = re.sub('([a-z0-9])([A-Z])', r'\1_\2', snake_case).lower()
                
                module_name = f"app.seeders.{snake_case}"
                # Import dynamique
                module = importlib.import_module(module_name)
                seeder_class = getattr(module, seeder_name)

                # Vérifier l'héritage
                if not issubclass(seeder_class, BaseSeeder):
                    print(f"❌ {seeder_name} n'hérite pas de BaseSeeder")
                    return False

                # Vérifier la méthode seed
                if not hasattr(seeder_class, "seed"):
                    print(f"❌ {seeder_name} n'a pas de méthode seed()")
                    return False

                print(f"✅ {seeder_name}")
            except Exception as e:
                print(f"❌ {seeder_name}: {e}")
                return False

        print("✅ Structure OK")
        return True
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False


def display_seeders_info() -> None:
    """Affiche les informations sur les seeders."""
    print("\n📊 Informations des seeders:")
    print("-" * 50)

    seeders_info = {
        "UserSeeder": "5 utilisateurs de test",
        "HouseSeeder": "2 maisons, 5 unités, 2 règlements",
        "EntityRoleSeeder": "5 rôles contextuels",
        "LeaseSeeder": "2 bails, 4 signatures",
        "PaymentSeeder": "2 portefeuilles, 4 paiements, 5 transactions",
        "ContributionSeeder": "2 cotisations, 2 paiements, 3 tours",
        "MeterReadingSeeder": "3 relevés, 2 factures",
        "CommunicationSeeder": "3 annonces, 2 lectures, 4 préférences",
        "SocialSeeder": "3 posts, 3 commentaires, 3 réactions",
        "SubscriptionSeeder": "3 abonnements",
    }

    for seeder, description in seeders_info.items():
        print(f"  {seeder:30s} → {description}")

    print("-" * 50)
    print(f"Total: {len(seeders_info)} seeders")


def main() -> int:
    """Point d'entrée."""
    print("=" * 50)
    print("🚀 Vérification des Seeders")
    print("=" * 50)

    # Check imports
    if not check_imports():
        return 1

    # Check structure
    if not check_seeder_structure():
        return 1

    # Display info
    display_seeders_info()

    print("\n" + "=" * 50)
    print("✅ Tous les vérifications sont passées !")
    print("=" * 50)
    print("\n📝 Pour exécuter les seeders, utilisez :")
    print("   python seed.py")
    print("\n📖 Pour plus d'informations :")
    print("   - Consultez SEEDERS_SUMMARY.md")
    print("   - Consultez SEEDERS.md")
    print("   - Consultez SEEDING_QUICK_START.md")

    return 0


if __name__ == "__main__":
    sys.exit(main())
