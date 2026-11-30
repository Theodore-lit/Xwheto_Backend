"""Seeder pour les plans et abonnements."""
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import SubscriptionStatus
from app.models.subscription import SubscriptionPlan, PlanFeature, Subscription
from app.seeders.base_seeder import BaseSeeder


class SubscriptionSeeder(BaseSeeder):
    """Seeder pour les plans d'abonnement."""

    async def seed(self) -> None:
        """Crée les plans et abonnements."""
        # Vérifier si des plans existent
        existing = await self.session.execute(select(SubscriptionPlan))
        if existing.scalars().first():
            print("[SKIP] Les plans d'abonnement existent déjà, seeding skippé")
            return

        now = datetime.now(timezone.utc)

        # Créer les plans d'abonnement
        plans = [
            SubscriptionPlan(
                id=uuid.UUID("60000000-0000-0000-0000-000000000001"),
                name="Free",
                price=Decimal("0"),
                billing_period="perpetuel",
                description="Plan gratuit avec fonctionnalités de base",
                is_active=True,
            ),
            SubscriptionPlan(
                id=uuid.UUID("60000000-0000-0000-0000-000000000002"),
                name="Pro",
                price=Decimal("9990"),  # 9990 CFA = environ 15 EUR
                billing_period="mensuel",
                description="Plan professionnel avec fonctionnalités avancées",
                is_active=True,
            ),
            SubscriptionPlan(
                id=uuid.UUID("60000000-0000-0000-0000-000000000003"),
                name="Enterprise",
                price=Decimal("29990"),
                billing_period="mensuel",
                description="Plan entreprise avec support prioritaire",
                is_active=True,
            ),
        ]

        for plan in plans:
            self.session.add(plan)

        # Flush les plans avant d'ajouter les features
        await self.session.flush()

        # Créer les features par plan
        features = [
            # Features du plan Free
            PlanFeature(
                id=uuid.UUID("61000000-0000-0000-0000-000000000001"),
                plan_id=uuid.UUID("60000000-0000-0000-0000-000000000001"),
                feature_key="basic_house_management",
                enabled=True,
            ),
            PlanFeature(
                id=uuid.UUID("61000000-0000-0000-0000-000000000002"),
                plan_id=uuid.UUID("60000000-0000-0000-0000-000000000001"),
                feature_key="announcement",
                enabled=True,
            ),
            PlanFeature(
                id=uuid.UUID("61000000-0000-0000-0000-000000000003"),
                plan_id=uuid.UUID("60000000-0000-0000-0000-000000000001"),
                feature_key="advanced_analytics",
                enabled=False,
            ),
            # Features du plan Pro
            PlanFeature(
                id=uuid.UUID("61000000-0000-0000-0000-000000000004"),
                plan_id=uuid.UUID("60000000-0000-0000-0000-000000000002"),
                feature_key="basic_house_management",
                enabled=True,
            ),
            PlanFeature(
                id=uuid.UUID("61000000-0000-0000-0000-000000000005"),
                plan_id=uuid.UUID("60000000-0000-0000-0000-000000000002"),
                feature_key="announcement",
                enabled=True,
            ),
            PlanFeature(
                id=uuid.UUID("61000000-0000-0000-0000-000000000006"),
                plan_id=uuid.UUID("60000000-0000-0000-0000-000000000002"),
                feature_key="advanced_analytics",
                enabled=True,
            ),
            PlanFeature(
                id=uuid.UUID("61000000-0000-0000-0000-000000000007"),
                plan_id=uuid.UUID("60000000-0000-0000-0000-000000000002"),
                feature_key="multi_properties",
                enabled=True,
            ),
            # Features du plan Enterprise
            PlanFeature(
                id=uuid.UUID("61000000-0000-0000-0000-000000000008"),
                plan_id=uuid.UUID("60000000-0000-0000-0000-000000000003"),
                feature_key="basic_house_management",
                enabled=True,
            ),
            PlanFeature(
                id=uuid.UUID("61000000-0000-0000-0000-000000000009"),
                plan_id=uuid.UUID("60000000-0000-0000-0000-000000000003"),
                feature_key="announcement",
                enabled=True,
            ),
            PlanFeature(
                id=uuid.UUID("61000000-0000-0000-0000-000000000010"),
                plan_id=uuid.UUID("60000000-0000-0000-0000-000000000003"),
                feature_key="advanced_analytics",
                enabled=True,
            ),
            PlanFeature(
                id=uuid.UUID("61000000-0000-0000-0000-000000000011"),
                plan_id=uuid.UUID("60000000-0000-0000-0000-000000000003"),
                feature_key="multi_properties",
                enabled=True,
            ),
            PlanFeature(
                id=uuid.UUID("61000000-0000-0000-0000-000000000012"),
                plan_id=uuid.UUID("60000000-0000-0000-0000-000000000003"),
                feature_key="priority_support",
                enabled=True,
            ),
        ]

        for feature in features:
            self.session.add(feature)

        # Créer les abonnements des utilisateurs
        subscriptions = [
            Subscription(
                id=uuid.UUID("62000000-0000-0000-0000-000000000001"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),  # Alice
                plan_id=uuid.UUID("60000000-0000-0000-0000-000000000002"),  # Pro
                status=SubscriptionStatus.ACTIF,
                started_at=now - timedelta(days=60),
                renewed_at=now - timedelta(days=30),
                expires_at=now + timedelta(days=30),
            ),
            Subscription(
                id=uuid.UUID("62000000-0000-0000-0000-000000000002"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000002"),  # Bob
                plan_id=uuid.UUID("60000000-0000-0000-0000-000000000001"),  # Free
                status=SubscriptionStatus.ACTIF,
                started_at=now - timedelta(days=120),
            ),
            Subscription(
                id=uuid.UUID("62000000-0000-0000-0000-000000000003"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000003"),  # Charlie
                plan_id=uuid.UUID("60000000-0000-0000-0000-000000000001"),  # Free
                status=SubscriptionStatus.ACTIF,
                started_at=now - timedelta(days=45),
            ),
            Subscription(
                id=uuid.UUID("62000000-0000-0000-0000-000000000004"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000004"),  # Diana
                plan_id=uuid.UUID("60000000-0000-0000-0000-000000000003"),  # Enterprise
                status=SubscriptionStatus.ACTIF,
                started_at=now - timedelta(days=180),
                renewed_at=now - timedelta(days=30),
                expires_at=now + timedelta(days=30),
            ),
            Subscription(
                id=uuid.UUID("62000000-0000-0000-0000-000000000005"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000005"),  # Eric
                plan_id=uuid.UUID("60000000-0000-0000-0000-000000000002"),  # Pro
                status=SubscriptionStatus.ACTIF,
                started_at=now - timedelta(days=90),
                renewed_at=now - timedelta(days=30),
                expires_at=now + timedelta(days=30),
            ),
        ]

        for subscription in subscriptions:
            self.session.add(subscription)

        await self.commit()
        print(
            f"[OK] {len(plans)} plans, {len(features)} features et {len(subscriptions)} abonnements créés"
        )
