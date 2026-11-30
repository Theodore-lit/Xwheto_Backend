"""Service — Baux (logique métier : création, signature, renouvellement, préavis)."""
import uuid
from datetime import date, datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError, ValidationError
from app.models.enums import (
    EntityType,
    Initiator,
    InvitationStatus,
    LeaseStatus,
    NoticeStatus,
    RenewalStatus,
    RoleStatus,
    RoleType,
    UnitStatus,
)
from app.models.lease import (
    DepartureNotice,
    Lease,
    LeaseRenewalRequest,
    LeaseSignature,
)
from app.models.user import EntityRole, User
from app.policies.lease_policy import LeasePolicy
from app.repositories.house_repository import HouseRepository
from app.repositories.lease_repository import LeaseRepository
from app.requests.leases import DepartureNoticeRequest, RenewLeaseRequest, SignLeaseRequest


class LeaseService:
    """Orchestre la création des baux, les signatures électroniques et les résiliations."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.house_repo = HouseRepository(db)
        self.lease_repo = LeaseRepository(db)

    # ------------------------------------------------------------------
    # Consultation
    # ------------------------------------------------------------------

    async def get_my_leases(self, user: User) -> list[Lease]:
        """Retourne les baux pertinents pour l'utilisateur.

        Locataire : ses propres baux.
        Bailleur : les baux de ses unités.
        """
        tenant_leases = await self.lease_repo.get_leases_for_tenant(user.id)
        bailleur_leases = await self.lease_repo.get_leases_for_bailleur(user.id)

        seen: set[uuid.UUID] = set()
        result: list[Lease] = []
        for lease in tenant_leases + bailleur_leases:
            if lease.id not in seen:
                seen.add(lease.id)
                result.append(lease)
        return result

    async def get_lease(self, user: User, lease_id: uuid.UUID) -> Lease:
        """Récupère un bail avec ses signatures (parties concernées uniquement)."""
        lease = await self.lease_repo.get_lease_with_signatures(lease_id)
        if lease is None:
            raise NotFoundError("Bail introuvable.")
        LeasePolicy.require_party_of_lease(user, lease.tenant_user_id, lease.unit_id)
        return lease

    # ------------------------------------------------------------------
    # Création via invitation
    # ------------------------------------------------------------------

    async def accept_invitation(self, token_hash: str, tenant: User) -> Lease:
        """Crée un bail à partir d'une invitation.

        - Vérifie que l'invitation est valide et non expirée.
        - Crée le bail avec un snapshot des montants de l'unité.
        - Attribue le rôle LOCATAIRE sur l'unité.
        - Marque l'invitation comme SIGNEE.
        """
        invitation = await self.lease_repo.get_invitation_by_token_hash(token_hash)
        if invitation is None:
            raise NotFoundError("Invitation introuvable ou lien invalide.")

        if invitation.status not in (InvitationStatus.ENVOYEE, InvitationStatus.VUE):
            raise ConflictError("Cette invitation a déjà été traitée ou a expiré.")

        now = datetime.now(timezone.utc)
        if invitation.expires_at and invitation.expires_at < now:
            invitation.status = InvitationStatus.EXPIREE
            await self.db.flush()
            raise ConflictError("Cette invitation a expiré.")

        unit = await self.house_repo.get_unit_by_id(invitation.unit_id)
        if unit is None:
            raise NotFoundError("Unité introuvable.")

        if unit.status == UnitStatus.OCCUPEE:
            raise ConflictError("Cette unité est déjà occupée.")

        # Vérification qu'il n'y a pas déjà un bail actif sur cette unité
        active_lease = await self.house_repo.get_active_lease_for_unit(unit.id)
        if active_lease is not None:
            raise ConflictError("Un bail actif existe déjà pour cette unité.")

        # Snapshot des montants au moment de la création (jamais modifiables après)
        lease = Lease(
            unit_id=unit.id,
            tenant_user_id=tenant.id,
            start_date=date.today(),
            status=LeaseStatus.EN_ATTENTE_SIGNATURE,
            # SNAPSHOT — ces valeurs ne changeront plus
            rent_amount=unit.rent_amount,
            deposit_amount=unit.deposit_amount,
            advance_amount=unit.advance_amount,
            extra_fees=unit.extra_fees,
            notice_period_days=unit.notice_period_days,
        )
        self.db.add(lease)
        await self.db.flush()
        await self.db.refresh(lease)

        # Rôle LOCATAIRE sur l'unité
        tenant_role = EntityRole(
            user_id=tenant.id,
            entity_type=EntityType.UNIT,
            entity_id=unit.id,
            role_type=RoleType.LOCATAIRE,
            status=RoleStatus.EN_ATTENTE,  # Actif après double signature
        )
        self.db.add(tenant_role)

        # Mise à jour de l'invitation
        invitation.lease_id = lease.id
        invitation.status = InvitationStatus.SIGNEE
        invitation.responded_at = now
        await self.db.flush()

        return await self.lease_repo.get_lease_with_signatures(lease.id)  # type: ignore[return-value]

    # ------------------------------------------------------------------
    # Signature électronique
    # ------------------------------------------------------------------

    async def sign_lease(
        self, user: User, lease_id: uuid.UUID, req: SignLeaseRequest
    ) -> Lease:
        """Enregistre la signature électronique d'un bail.

        Quand les deux parties ont signé, le bail passe en ACTIF
        et l'unité est marquée OCCUPEE.
        """
        lease = await self.lease_repo.get_lease_with_signatures(lease_id)
        if lease is None:
            raise NotFoundError("Bail introuvable.")

        if lease.status != LeaseStatus.EN_ATTENTE_SIGNATURE:
            raise ConflictError("Ce bail ne peut plus être signé (statut incompatible).")

        # Vérification que le signataire est partie prenante
        LeasePolicy.require_party_of_lease(user, lease.tenant_user_id, lease.unit_id)

        # Vérification qu'il n'a pas déjà signé
        existing_sig = await self.lease_repo.get_signature_by_user(lease_id, user.id)
        if existing_sig is not None:
            raise ConflictError("Vous avez déjà signé ce bail.")

        signature = LeaseSignature(
            lease_id=lease_id,
            user_id=user.id,
            signature_data=req.signature_data,
            ip_address=req.ip_address,
        )
        await self.lease_repo.add_signature(signature)

        # Recharge pour compter les signatures
        total_signatures = await self.lease_repo.count_signatures(lease_id)

        # Les deux parties ont signé → bail ACTIF
        if total_signatures >= 2:
            lease.status = LeaseStatus.ACTIF

            # L'unité devient OCCUPEE
            unit = await self.house_repo.get_unit_by_id(lease.unit_id)
            if unit:
                await self.house_repo.update_unit_status(unit, UnitStatus.OCCUPEE)

            # Le rôle LOCATAIRE devient ACTIF
            from sqlalchemy import select
            from app.models.user import EntityRole as ER
            stmt = (
                select(ER)
                .where(
                    ER.user_id == lease.tenant_user_id,
                    ER.entity_id == lease.unit_id,
                    ER.entity_type == EntityType.UNIT,
                    ER.role_type == RoleType.LOCATAIRE,
                )
            )
            result = await self.db.execute(stmt)
            tenant_role = result.scalar_one_or_none()
            if tenant_role:
                tenant_role.status = RoleStatus.ACTIF

            await self.db.flush()

        return await self.lease_repo.get_lease_with_signatures(lease_id)  # type: ignore[return-value]

    # ------------------------------------------------------------------
    # Renouvellement
    # ------------------------------------------------------------------

    async def request_renewal(
        self, user: User, lease_id: uuid.UUID, req: RenewLeaseRequest
    ) -> LeaseRenewalRequest:
        """Soumet une demande de renouvellement de bail."""
        lease = await self.lease_repo.get_lease_with_signatures(lease_id)
        if lease is None:
            raise NotFoundError("Bail introuvable.")
        if lease.status != LeaseStatus.ACTIF:
            raise ConflictError("Le renouvellement n'est possible que pour un bail actif.")

        LeasePolicy.require_party_of_lease(user, lease.tenant_user_id, lease.unit_id)

        renewal = LeaseRenewalRequest(
            lease_id=lease_id,
            requested_by_user_id=user.id,
            status=RenewalStatus.EN_ATTENTE,
            new_end_date=req.new_end_date,
        )
        return await self.lease_repo.add_renewal_request(renewal)

    async def confirm_renewal(
        self, user: User, renewal_id: uuid.UUID
    ) -> LeaseRenewalRequest:
        """Le bailleur confirme une demande de renouvellement."""
        renewal = await self.lease_repo.get_renewal_request(renewal_id)
        if renewal is None:
            raise NotFoundError("Demande de renouvellement introuvable.")
        if renewal.status != RenewalStatus.EN_ATTENTE:
            raise ConflictError("Cette demande a déjà été traitée.")

        lease = await self.lease_repo.get_lease_with_signatures(renewal.lease_id)
        if lease is None:
            raise NotFoundError("Bail introuvable.")

        LeasePolicy.require_bailleur_on_unit(user, lease.unit_id)

        renewal.status = RenewalStatus.CONFIRME
        renewal.confirmed_at = datetime.now(timezone.utc)

        # Mise à jour de la date de fin du bail
        if renewal.new_end_date:
            lease.end_date = renewal.new_end_date
        lease.status = LeaseStatus.RENOUVELE

        await self.db.flush()
        return renewal

    # ------------------------------------------------------------------
    # Préavis de départ
    # ------------------------------------------------------------------

    async def submit_departure_notice(
        self, user: User, lease_id: uuid.UUID, req: DepartureNoticeRequest
    ) -> DepartureNotice:
        """Enregistre un préavis de départ.

        Vérifie que la date d'effet respecte le préavis légal configuré sur le bail.
        """
        lease = await self.lease_repo.get_lease_with_signatures(lease_id)
        if lease is None:
            raise NotFoundError("Bail introuvable.")
        if lease.status != LeaseStatus.ACTIF:
            raise ConflictError("Le préavis ne peut être émis que pour un bail actif.")

        LeasePolicy.require_party_of_lease(user, lease.tenant_user_id, lease.unit_id)

        # Vérification qu'il n'y a pas déjà un préavis en cours
        existing = await self.lease_repo.get_active_notice_for_lease(lease_id)
        if existing is not None:
            raise ConflictError("Un préavis est déjà en cours pour ce bail.")

        # Vérification du délai de préavis légal
        notice_date = date.today()
        from datetime import timedelta
        min_effective = notice_date + timedelta(days=lease.notice_period_days)
        if req.effective_date < min_effective:
            raise ValidationError(
                f"La date d'effet doit être au minimum le {min_effective.isoformat()} "
                f"(préavis de {lease.notice_period_days} jours)."
            )

        # Détermine l'initiateur
        initiator = (
            Initiator.LOCATAIRE
            if user.id == lease.tenant_user_id
            else Initiator.BAILLEUR
        )

        notice = DepartureNotice(
            lease_id=lease_id,
            initiated_by=initiator,
            reason=req.reason,
            notice_date=notice_date,
            effective_date=req.effective_date,
            status=NoticeStatus.EN_COURS,
        )
        return await self.lease_repo.add_departure_notice(notice)
