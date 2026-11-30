"""Repository — Cotisations collectives et paiements."""
import uuid
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.contribution import Contribution, ContributionPayment
from app.models.enums import ContributionPaymentStatus, ContributionStatus
from app.repositories.base import BaseRepository


class ContributionRepository(BaseRepository[Contribution]):
    """Accès base de données pour les cotisations collectives."""

    def __init__(self, db) -> None:
        super().__init__(Contribution, db)

    async def get_by_id_with_payments(self, contribution_id: uuid.UUID) -> Contribution | None:
        """Récupère une cotisation avec ses lignes de paiement par unité."""
        stmt = (
            select(Contribution)
            .where(Contribution.id == contribution_id)
            .options(selectinload(Contribution.payments))
        )
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def get_by_house(self, house_id: uuid.UUID) -> list[Contribution]:
        """Liste les cotisations d'une maison avec paiements."""
        stmt = (
            select(Contribution)
            .where(Contribution.house_id == house_id)
            .options(selectinload(Contribution.payments))
            .order_by(Contribution.created_at.desc())
        )
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def get_payment(self, payment_id: uuid.UUID) -> ContributionPayment | None:
        """Récupère une ligne de paiement spécifique."""
        stmt = (
            select(ContributionPayment)
            .where(ContributionPayment.id == payment_id)
            .options(selectinload(ContributionPayment.contribution))
        )
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def get_payments_for_unit(self, unit_id: uuid.UUID) -> list[ContributionPayment]:
        """Récupère les cotisations assignées à une unité."""
        stmt = (
            select(ContributionPayment)
            .where(ContributionPayment.unit_id == unit_id)
            .options(selectinload(ContributionPayment.contribution))
            .order_by(ContributionPayment.created_at.desc())
        )
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def add_payments(self, payments: list[ContributionPayment]) -> None:
        """Insère les parts individuelles de paiement par unité."""
        self.db.add_all(payments)
        await self.db.flush()
