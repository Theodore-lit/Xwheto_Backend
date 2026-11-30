"""Service — Cotisations collectives (répartition automatique par unité)."""
import uuid
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError
from app.models.contribution import Contribution, ContributionPayment
from app.models.enums import ContributionPaymentStatus, ContributionStatus, EntityType, RoleStatus, RoleType
from app.models.user import User
from app.repositories.contribution_repository import ContributionRepository
from app.repositories.house_repository import HouseRepository
from app.requests.communication import CreateContributionRequest, PayContributionRequest


class ContributionService:
    """Orchestre la création et le règlement des cotisations collectives."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.contrib_repo = ContributionRepository(db)
        self.house_repo = HouseRepository(db)

    async def create_contribution(self, user: User, req: CreateContributionRequest) -> Contribution:
        """Crée une cotisation et génère automatiquement la répartition par unité."""
        house = await self.house_repo.get_by_id(req.house_id)
        if not house:
            raise NotFoundError("Maison introuvable.")

        # Vérification des droits : bailleur ou locataire de la maison
        has_access = (house.owner_user_id == user.id) or any(
            r.entity_type == EntityType.HOUSE
            and r.entity_id == house.id
            and r.status == RoleStatus.ACTIF
            for r in user.entity_roles
        )
        if not has_access:
            raise PermissionDeniedError("Vous n'avez pas accès à cette maison pour créer une cotisation.")

        # Récupération de toutes les unités de la maison
        units = await self.house_repo.get_units_by_house(req.house_id)
        if not units:
            raise ConflictError("Impossible de créer une cotisation : aucune unité dans cette maison.")

        # Création de l'entête de cotisation
        contribution = Contribution(
            house_id=req.house_id,
            created_by=user.id,
            title=req.title,
            description=req.description,
            amount_per_unit=req.amount_per_unit,
            due_date=req.due_date,
            justificatif_url=req.justificatif_url,
            status=ContributionStatus.OUVERTE,
        )
        self.db.add(contribution)
        await self.db.flush()
        await self.db.refresh(contribution)

        # Répartition automatique : une ligne de paiement par unité
        payments = [
            ContributionPayment(
                contribution_id=contribution.id,
                unit_id=u.id,
                amount=req.amount_per_unit,
                status=ContributionPaymentStatus.NON_PAYE,
            )
            for u in units
        ]
        await self.contrib_repo.add_payments(payments)

        # Notification asynchrone aux résidents
        from app.tasks.notification_tasks import notify_contribution_created_task
        import asyncio
        asyncio.create_task(notify_contribution_created_task(contribution.id, self.db))

        return await self.contrib_repo.get_by_id_with_payments(contribution.id)  # type: ignore[return-value]

    async def pay_contribution(
        self, user: User, payment_id: uuid.UUID, req: PayContributionRequest
    ) -> ContributionPayment:
        """Enregistre le paiement de la cotisation pour une unité."""
        payment = await self.contrib_repo.get_payment(payment_id)
        if not payment:
            raise NotFoundError("Ligne de cotisation introuvable.")

        if payment.status == ContributionPaymentStatus.PAYE:
            raise ConflictError("Cette cotisation a déjà été payée.")

        payment.status = ContributionPaymentStatus.PAYE
        payment.paid_at = datetime.now(timezone.utc)
        payment.user_id = user.id
        payment.payment_method = req.payment_method

        await self.db.flush()
        await self.db.refresh(payment)

        # Vérifier si toutes les parts sont payées pour clôturer la cotisation
        contrib = await self.contrib_repo.get_by_id_with_payments(payment.contribution_id)
        if contrib and all(p.status == ContributionPaymentStatus.PAYE for p in contrib.payments):
            contrib.status = ContributionStatus.CLOTUREE
            await self.db.flush()

        return payment

    async def get_contributions_for_house(self, house_id: uuid.UUID) -> list[Contribution]:
        """Retourne les cotisations d'une maison."""
        return await self.contrib_repo.get_by_house(house_id)
