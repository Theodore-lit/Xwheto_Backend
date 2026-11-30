"""Repository — Maisons et unités (accès DB pur, aucune logique métier)."""
import uuid

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.enums import LeaseStatus, RoleStatus, RoleType, EntityType, UnitStatus
from app.models.house import House, HouseRule, HouseRuleAcceptance, Unit
from app.models.lease import Lease
from app.models.user import EntityRole
from app.repositories.base import BaseRepository


class HouseRepository(BaseRepository[House]):
    """Requêtes DB centrées sur les maisons et leurs unités."""

    def __init__(self, db) -> None:
        super().__init__(House, db)

    # ------------------------------------------------------------------
    # Maisons
    # ------------------------------------------------------------------

    async def get_houses_by_owner(self, owner_user_id: uuid.UUID) -> list[House]:
        """Retourne toutes les maisons possédées par un utilisateur."""
        stmt = (
            select(House)
            .where(House.owner_user_id == owner_user_id)
            .order_by(House.created_at.desc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_house_with_units(self, house_id: uuid.UUID) -> House | None:
        """Charge une maison avec ses unités en une seule requête (evite N+1)."""
        stmt = (
            select(House)
            .where(House.id == house_id)
            .options(selectinload(House.units))
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_house_for_owner(
        self, house_id: uuid.UUID, owner_user_id: uuid.UUID
    ) -> House | None:
        """Récupère une maison uniquement si l'utilisateur en est propriétaire (isolation US1.10)."""
        stmt = (
            select(House)
            .where(House.id == house_id, House.owner_user_id == owner_user_id)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_houses_accessible_by_tenant(
        self, tenant_user_id: uuid.UUID
    ) -> list[House]:
        """Retourne les maisons dont l'utilisateur est locataire actif d'une unité."""
        stmt = (
            select(House)
            .join(Unit, Unit.house_id == House.id)
            .join(
                EntityRole,
                (EntityRole.entity_id == Unit.id)
                & (EntityRole.entity_type == EntityType.UNIT)
                & (EntityRole.user_id == tenant_user_id)
                & (EntityRole.role_type == RoleType.LOCATAIRE)
                & (EntityRole.status == RoleStatus.ACTIF),
            )
            .distinct()
            .order_by(House.name)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    # ------------------------------------------------------------------
    # Unités
    # ------------------------------------------------------------------

    async def get_units_by_house(self, house_id: uuid.UUID) -> list[Unit]:
        """Retourne toutes les unités d'une maison."""
        stmt = (
            select(Unit)
            .where(Unit.house_id == house_id)
            .order_by(Unit.label)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_unit_by_id(self, unit_id: uuid.UUID) -> Unit | None:
        """Récupère une unité par son identifiant."""
        return await self.db.get(Unit, unit_id)

    async def get_unit_with_house(self, unit_id: uuid.UUID) -> Unit | None:
        """Récupère une unité avec sa maison parente chargée."""
        stmt = (
            select(Unit)
            .where(Unit.id == unit_id)
            .options(selectinload(Unit.house))
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_active_lease_for_unit(self, unit_id: uuid.UUID) -> Lease | None:
        """Retourne le bail actif d'une unité s'il existe."""
        stmt = (
            select(Lease)
            .where(Lease.unit_id == unit_id, Lease.status == LeaseStatus.ACTIF)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def add_unit(self, unit: Unit) -> Unit:
        """Persiste une nouvelle unité."""
        self.db.add(unit)
        await self.db.flush()
        await self.db.refresh(unit)
        return unit

    async def update_unit_status(self, unit: Unit, status: UnitStatus) -> Unit:
        """Met à jour le statut d'occupation d'une unité."""
        unit.status = status
        await self.db.flush()
        return unit

    # ------------------------------------------------------------------
    # Règlement intérieur
    # ------------------------------------------------------------------

    async def get_latest_rule(self, house_id: uuid.UUID) -> HouseRule | None:
        """Retourne la dernière version du règlement intérieur d'une maison."""
        stmt = (
            select(HouseRule)
            .where(HouseRule.house_id == house_id)
            .order_by(HouseRule.version.desc())
            .limit(1)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_rule_acceptance(
        self, house_rule_id: uuid.UUID, user_id: uuid.UUID
    ) -> HouseRuleAcceptance | None:
        """Vérifie si un utilisateur a accepté une version du règlement."""
        stmt = (
            select(HouseRuleAcceptance)
            .where(
                HouseRuleAcceptance.house_rule_id == house_rule_id,
                HouseRuleAcceptance.user_id == user_id,
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
