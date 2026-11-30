"""Service — Abonnements et vérification de feature flags par plan."""
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError
from app.models.enums import SubscriptionStatus
from app.models.subscription import Subscription, SubscriptionPlan
from app.models.user import User
from app.repositories.subscription_repository import SubscriptionRepository
from app.requests.admin import SubscribePlanRequest


class SubscriptionService:
    """Gestion des abonnements et contrôle d'accès aux fonctionnalités par plan."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.sub_repo = SubscriptionRepository(db)

    async def check_feature_flag(self, user_id: uuid.UUID, feature_key: str) -> bool:
        """Vérifie si l'utilisateur possède un plan actif autorisant une feature donnée."""
        subscription = await self.sub_repo.get_user_subscription(user_id)
        if not subscription:
            # Plan gratuit par défaut : vérifier si le plan Free autorise la feature
            plans = await self.sub_repo.get_active_plans()
            free_plan = next((p for p in plans if p.name.lower() in ("free", "gratuit")), None)
            if not free_plan:
                return False
            plan_id = free_plan.id
        else:
            plan_id = subscription.plan_id

        features = await self.sub_repo.get_plan_features(plan_id)
        return any(f.feature_key == feature_key and f.enabled for f in features)

    async def subscribe(self, user: User, req: SubscribePlanRequest) -> Subscription:
        """Souscription à un plan d'abonnement."""
        plan = await self.sub_repo.get_by_id(req.plan_id)
        if not plan or not plan.is_active:
            raise NotFoundError("Plan d'abonnement introuvable ou inactif.")

        now = datetime.now(timezone.utc)
        sub = Subscription(
            user_id=user.id,
            plan_id=plan.id,
            status=SubscriptionStatus.ACTIF,
            started_at=now,
            expires_at=now + timedelta(days=30),
        )
        return await self.sub_repo.add_subscription(sub)
