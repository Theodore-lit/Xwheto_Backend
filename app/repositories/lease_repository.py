"""Repository — Baux, invitations et signatures (accès DB pur, aucune logique métier)."""
import uuid

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.enums import InvitationStatus, LeaseStatus, RoleStatus, RoleType, EntityType
from app.models.lease import (
    DepartureNotice,
    Lease,
    LeaseInvitation,
    LeaseRenewalRequest,
    LeaseSignature,
)
from app.models.user import EntityRole
from app.repositories.base import BaseRepository


class LeaseRepository(BaseRepository[Lease]):
    """Requêtes DB centrées sur les baux et leurs documents associés."""

    def __init__(self, db) -> None:
        super().__init__(Lease, db)

    # ------------------------------------------------------------------
    # Baux
    # ------------------------------------------------------------------

    async def get_lease_with_signatures(self, lease_id: uuid.UUID) -> Lease | None:
        """Charge un bail avec ses signatures (evite N+1)."""
        stmt = (
            select(Lease)
            .where(Lease.id == lease_id)
            .options(selectinload(Lease.signatures))
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_leases_for_tenant(self, tenant_user_id: uuid.UUID) -> list[Lease]:
        """Retourne tous les baux d'un locataire (cloisonnement US1.10)."""
        stmt = (
            select(Lease)
            .where(Lease.tenant_user_id == tenant_user_id)
            .order_by(Lease.start_date.desc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_leases_for_unit(self, unit_id: uuid.UUID) -> list[Lease]:
        """Retourne l'historique complet des baux d'une unité."""
        stmt = (
            select(Lease)
            .where(Lease.unit_id == unit_id)
            .order_by(Lease.start_date.desc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_leases_for_bailleur(self, owner_user_id: uuid.UUID) -> list[Lease]:
        """Retourne tous les baux des unités d'un bailleur (via EntityRole sur units)."""
        stmt = (
            select(Lease)
            .join(
                EntityRole,
                (EntityRole.entity_id == Lease.unit_id)
                & (EntityRole.entity_type == EntityType.UNIT)
                & (EntityRole.user_id == owner_user_id)
                & (EntityRole.role_type == RoleType.BAILLEUR)
                & (EntityRole.status == RoleStatus.ACTIF),
            )
            .order_by(Lease.start_date.desc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_active_lease_for_tenant_on_unit(
        self, tenant_user_id: uuid.UUID, unit_id: uuid.UUID
    ) -> Lease | None:
        """Retourne le bail actif d'un locataire sur une unité spécifique."""
        stmt = (
            select(Lease)
            .where(
                Lease.tenant_user_id == tenant_user_id,
                Lease.unit_id == unit_id,
                Lease.status == LeaseStatus.ACTIF,
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    # ------------------------------------------------------------------
    # Invitations
    # ------------------------------------------------------------------

    async def get_invitation_by_token_hash(
        self, token_hash: str
    ) -> LeaseInvitation | None:
        """Récupère une invitation par son hash de token (lien sécurisé)."""
        stmt = (
            select(LeaseInvitation)
            .where(LeaseInvitation.token_hash == token_hash)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_pending_invitation_for_unit(
        self, unit_id: uuid.UUID
    ) -> LeaseInvitation | None:
        """Retourne l'invitation en cours (ENVOYEE ou VUE) pour une unité."""
        stmt = (
            select(LeaseInvitation)
            .where(
                LeaseInvitation.unit_id == unit_id,
                LeaseInvitation.status.in_(
                    [InvitationStatus.ENVOYEE, InvitationStatus.VUE]
                ),
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def add_invitation(self, invitation: LeaseInvitation) -> LeaseInvitation:
        """Persiste une nouvelle invitation."""
        self.db.add(invitation)
        await self.db.flush()
        await self.db.refresh(invitation)
        return invitation

    # ------------------------------------------------------------------
    # Signatures
    # ------------------------------------------------------------------

    async def get_signature_by_user(
        self, lease_id: uuid.UUID, user_id: uuid.UUID
    ) -> LeaseSignature | None:
        """Vérifie si un utilisateur a déjà signé un bail."""
        stmt = (
            select(LeaseSignature)
            .where(
                LeaseSignature.lease_id == lease_id,
                LeaseSignature.user_id == user_id,
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def add_signature(self, signature: LeaseSignature) -> LeaseSignature:
        """Enregistre une signature électronique."""
        self.db.add(signature)
        await self.db.flush()
        await self.db.refresh(signature)
        return signature

    async def count_signatures(self, lease_id: uuid.UUID) -> int:
        """Compte le nombre de signatures pour un bail."""
        stmt = (
            select(LeaseSignature)
            .where(LeaseSignature.lease_id == lease_id)
        )
        result = await self.db.execute(stmt)
        return len(result.scalars().all())

    # ------------------------------------------------------------------
    # Renouvellements
    # ------------------------------------------------------------------

    async def add_renewal_request(
        self, req: LeaseRenewalRequest
    ) -> LeaseRenewalRequest:
        """Enregistre une demande de renouvellement."""
        self.db.add(req)
        await self.db.flush()
        await self.db.refresh(req)
        return req

    async def get_renewal_request(
        self, renewal_id: uuid.UUID
    ) -> LeaseRenewalRequest | None:
        """Récupère une demande de renouvellement."""
        return await self.db.get(LeaseRenewalRequest, renewal_id)

    # ------------------------------------------------------------------
    # Préavis de départ
    # ------------------------------------------------------------------

    async def get_active_notice_for_lease(
        self, lease_id: uuid.UUID
    ) -> DepartureNotice | None:
        """Vérifie si un préavis est déjà en cours pour ce bail."""
        from app.models.enums import NoticeStatus
        stmt = (
            select(DepartureNotice)
            .where(
                DepartureNotice.lease_id == lease_id,
                DepartureNotice.status == NoticeStatus.EN_COURS,
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def add_departure_notice(self, notice: DepartureNotice) -> DepartureNotice:
        """Enregistre un préavis de départ."""
        self.db.add(notice)
        await self.db.flush()
        await self.db.refresh(notice)
        return notice
