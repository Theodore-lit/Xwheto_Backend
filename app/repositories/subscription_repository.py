"""Repository — Abonnements et Feature Flags par plan."""
import uuid

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.enums import SubscriptionStatus
from app.models.subscription import PlanFeature, Subscription, SubscriptionPlan
from app.repositories.base import BaseRepository


class SubscriptionRepository(BaseRepository[SubscriptionPlan]):
    """Accès aux plans d'abonnement et abonnements utilisateurs."""

    def __init__(self, db) -> None:
        super().__init__(SubscriptionPlan, db)

    async def get_active_plans(self) -> list[SubscriptionPlan]:
        stmt = select(SubscriptionPlan).where(SubscriptionPlan.is_active == True)
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def get_plan_features(self, plan_id: uuid.UUID) -> list[PlanFeature]:
        stmt = select(PlanFeature).where(PlanFeature.plan_id == plan_id)
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def get_user_subscription(self, user_id: uuid.UUID) -> Subscription | None:
        stmt = (
            select(Subscription)
            .where(Subscription.user_id == user_id, Subscription.status == SubscriptionStatus.ACTIF)
            .order_by(Subscription.started_at.desc())
            .limit(1)
        )
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def add_subscription(self, sub: Subscription) -> Subscription:
        self.db.add(sub)
        await self.db.flush()
        await self.db.refresh(sub)
        return sub
