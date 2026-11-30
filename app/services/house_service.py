"""Service — Maisons et unités (logique métier, orchestration)."""
import hashlib
import secrets
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError
from app.models.enums import EntityType, InvitationStatus, RoleStatus, RoleType, UnitStatus
from app.models.house import House, Unit
from app.models.lease import LeaseInvitation
from app.models.user import EntityRole, User
from app.policies.house_policy import HousePolicy
from app.repositories.house_repository import HouseRepository
from app.repositories.lease_repository import LeaseRepository
from app.requests.houses import (
    CreateHouseRequest,
    CreateUnitRequest,
    InviteTenantRequest,
    UpdateHouseRequest,
    UpdateUnitRequest,
)


class HouseService:
    """Orchestre la création, la gestion et l'accès aux maisons et unités."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.house_repo = HouseRepository(db)
        self.lease_repo = LeaseRepository(db)

    # ------------------------------------------------------------------
    # Maisons
    # ------------------------------------------------------------------

    async def create_house(self, user: User, req: CreateHouseRequest) -> House:
        """Crée une nouvelle maison et attribue le rôle BAILLEUR au créateur."""
        house = House(
            owner_user_id=user.id,
            name=req.name,
            address=req.address,
            city=req.city,
            photo_url=req.photo_url,
        )
        self.db.add(house)
        await self.db.flush()
        await self.db.refresh(house)

        # Attribution du rôle contextuel BAILLEUR sur cette maison
        role = EntityRole(
            user_id=user.id,
            entity_type=EntityType.HOUSE,
            entity_id=house.id,
            role_type=RoleType.BAILLEUR,
            status=RoleStatus.ACTIF,
        )
        self.db.add(role)
        await self.db.flush()
        return house

    async def update_house(
        self, user: User, house_id: uuid.UUID, req: UpdateHouseRequest
    ) -> House:
        """Met à jour une maison (réservé au propriétaire)."""
        house = await self.house_repo.get_by_id(house_id)
        if house is None:
            raise NotFoundError("Maison introuvable.")
        if house.owner_user_id != user.id:
            raise PermissionDeniedError(
                "Accès refusé : vous n'êtes pas le propriétaire de cette maison."
            )
        update_data = req.model_dump(exclude_none=True)
        return await self.house_repo.update(house, update_data)

    async def get_house_with_units(self, user: User, house_id: uuid.UUID) -> House:
        """Récupère une maison avec ses unités (bailleur ou locataire actif)."""
        house = await self.house_repo.get_house_with_units(house_id)
        if house is None:
            raise NotFoundError("Maison introuvable.")

        # Le bailleur peut accéder à ses propres maisons
        if house.owner_user_id == user.id:
            return house

        # Un locataire actif d'une unité de cette maison peut accéder à la maison
        is_tenant = any(
            r.entity_type == EntityType.UNIT
            and r.role_type == RoleType.LOCATAIRE
            and r.status == RoleStatus.ACTIF
            for r in user.entity_roles
        )
        if not is_tenant:
            raise PermissionDeniedError(
                "Accès refusé : vous n'avez pas accès à cette maison."
            )
        return house

    async def get_my_houses(self, user: User) -> list[House]:
        """Retourne les maisons pertinentes pour l'utilisateur.

        Bailleurs : leurs maisons. Locataires : les maisons de leurs unités actives.
        Fusionne sans doublon.
        """
        owned = await self.house_repo.get_houses_by_owner(user.id)
        rented = await self.house_repo.get_houses_accessible_by_tenant(user.id)

        seen: set[uuid.UUID] = set()
        result: list[House] = []
        for h in owned + rented:
            if h.id not in seen:
                seen.add(h.id)
                result.append(h)
        return result

    # ------------------------------------------------------------------
    # Unités
    # ------------------------------------------------------------------

    async def create_unit(
        self, user: User, house_id: uuid.UUID, req: CreateUnitRequest
    ) -> Unit:
        """Crée une unité dans une maison (réservé au bailleur propriétaire)."""
        house = await self.house_repo.get_by_id(house_id)
        if house is None:
            raise NotFoundError("Maison introuvable.")
        if house.owner_user_id != user.id:
            raise PermissionDeniedError(
                "Accès refusé : vous n'êtes pas le propriétaire de cette maison."
            )

        unit = Unit(
            house_id=house_id,
            type=req.type,
            label=req.label,
            status=UnitStatus.LIBRE,
            rent_amount=req.rent_amount,
            deposit_amount=req.deposit_amount,
            advance_amount=req.advance_amount,
            extra_fees=req.extra_fees,
            notice_period_days=req.notice_period_days,
        )
        self.db.add(unit)
        await self.db.flush()
        await self.db.refresh(unit)

        # Attribution du rôle BAILLEUR sur l'unité
        role = EntityRole(
            user_id=user.id,
            entity_type=EntityType.UNIT,
            entity_id=unit.id,
            role_type=RoleType.BAILLEUR,
            status=RoleStatus.ACTIF,
        )
        self.db.add(role)
        await self.db.flush()
        return unit

    async def update_unit(
        self, user: User, unit_id: uuid.UUID, req: UpdateUnitRequest
    ) -> Unit:
        """Met à jour une unité (réservé au bailleur propriétaire)."""
        unit = await self.house_repo.get_unit_with_house(unit_id)
        if unit is None:
            raise NotFoundError("Unité introuvable.")
        if unit.house.owner_user_id != user.id:
            raise PermissionDeniedError(
                "Accès refusé : vous n'êtes pas le propriétaire de cette unité."
            )
        update_data = req.model_dump(exclude_none=True)
        return await self.house_repo.update(unit, update_data)

    async def get_unit(self, user: User, unit_id: uuid.UUID) -> Unit:
        """Récupère une unité (bailleur ou locataire actif uniquement)."""
        unit = await self.house_repo.get_unit_with_house(unit_id)
        if unit is None:
            raise NotFoundError("Unité introuvable.")
        HousePolicy.require_access_to_unit(user, unit_id)
        return unit

    async def get_units_for_house(
        self, user: User, house_id: uuid.UUID
    ) -> list[Unit]:
        """Retourne les unités d'une maison (bailleur uniquement)."""
        house = await self.house_repo.get_by_id(house_id)
        if house is None:
            raise NotFoundError("Maison introuvable.")
        if house.owner_user_id != user.id:
            raise PermissionDeniedError(
                "Accès refusé : vous n'êtes pas le propriétaire de cette maison."
            )
        return await self.house_repo.get_units_by_house(house_id)

    # ------------------------------------------------------------------
    # Invitation de locataire
    # ------------------------------------------------------------------

    async def invite_tenant(
        self, user: User, unit_id: uuid.UUID, req: InviteTenantRequest
    ) -> LeaseInvitation:
        """Invite un locataire sur une unité libre.

        - Vérifie que le demandeur est bailleur (propriétaire) sur l'unité.
        - Vérifie qu'il n'y a pas d'invitation en cours ni de bail actif.
        - Génère un token URL-safe (stocké hashé en DB, jamais en clair).
        """
        unit = await self.house_repo.get_unit_with_house(unit_id)
        if unit is None:
            raise NotFoundError("Unité introuvable.")

        if unit.house.owner_user_id != user.id:
            raise PermissionDeniedError(
                "Accès refusé : vous n'êtes pas le propriétaire de cette unité."
            )

        if unit.status == UnitStatus.OCCUPEE:
            raise ConflictError(
                "Cette unité est déjà occupée. "
                "Terminez le bail actuel avant d'inviter un nouveau locataire."
            )

        existing = await self.lease_repo.get_pending_invitation_for_unit(unit_id)
        if existing is not None:
            raise ConflictError(
                "Une invitation est déjà en cours pour cette unité. "
                "Annulez-la avant d'en créer une nouvelle."
            )

        # Token URL-safe 256 bits — stocké en hash SHA-256 en DB
        raw_token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
        expires_at = datetime.now(timezone.utc) + timedelta(days=7)

        invitation = LeaseInvitation(
            unit_id=unit_id,
            invited_by_user_id=user.id,
            invitee_user_id=req.invitee_user_id,
            invitee_phone=req.invitee_phone,
            invitee_email=req.invitee_email,
            token_hash=token_hash,
            status=InvitationStatus.ENVOYEE,
            expires_at=expires_at,
        )
        return await self.lease_repo.add_invitation(invitation)
