"""Service — Relevés de compteurs (validation croisée, idempotence hors-ligne)."""
import uuid
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError
from app.models.enums import EntityType, LeaseStatus, ReadingStatus, RoleStatus, RoleType
from app.models.meter_reading import MeterReading
from app.models.user import User
from app.policies.lease_policy import LeasePolicy
from app.repositories.house_repository import HouseRepository
from app.repositories.lease_repository import LeaseRepository
from app.repositories.meter_reading_repository import MeterReadingRepository
from app.requests.meter_readings import ReviewMeterReadingRequest, SubmitMeterReadingRequest


class MeterReadingService:
    """Orchestre la saisie et la validation croisée des relevés d'index."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.meter_repo = MeterReadingRepository(db)
        self.lease_repo = LeaseRepository(db)
        self.house_repo = HouseRepository(db)

    async def submit_reading(
        self, user: User, req: SubmitMeterReadingRequest
    ) -> MeterReading:
        """Soumet un nouveau relevé de compteur.

        - Idempotence : si client_request_id existe déjà, retourne l'existant.
        - Vérifie que le bail est actif et que le soumettant est partie prenante.
        """
        # Idempotence hors-ligne
        if req.client_request_id is not None:
            existing = await self.meter_repo.get_reading_by_client_request_id(
                req.client_request_id
            )
            if existing is not None:
                return existing

        # Vérification du bail
        lease = await self.lease_repo.get_lease_with_signatures(req.lease_id)
        if lease is None:
            raise NotFoundError("Bail introuvable.")
        if lease.status != LeaseStatus.ACTIF:
            raise ConflictError("Les relevés ne peuvent être soumis que sur un bail actif.")

        # Vérification de l'accès (partie prenante du bail)
        LeasePolicy.require_party_of_lease(user, lease.tenant_user_id, lease.unit_id)

        reading = MeterReading(
            unit_id=lease.unit_id,
            lease_id=req.lease_id,
            type=req.type,
            value=req.value,
            photo_url=req.photo_url,
            submitted_by_user_id=user.id,
            status=ReadingStatus.EN_ATTENTE,
            client_request_id=req.client_request_id,
        )
        self.db.add(reading)
        await self.db.flush()
        await self.db.refresh(reading)
        return reading

    async def review_reading(
        self, user: User, reading_id: uuid.UUID, req: ReviewMeterReadingRequest
    ) -> MeterReading:
        """Approuve ou conteste un relevé (validation croisée obligatoire).

        RÈGLE CRITIQUE : le validateur ne peut pas être l'auteur de la saisie.
        """
        reading = await self.meter_repo.get_by_id(reading_id)
        if reading is None:
            raise NotFoundError("Relevé introuvable.")
        if reading.status != ReadingStatus.EN_ATTENTE:
            raise ConflictError("Ce relevé a déjà été traité.")

        # Vérification de l'accès au bail
        lease = await self.lease_repo.get_lease_with_signatures(reading.lease_id)
        if lease is None:
            raise NotFoundError("Bail associé introuvable.")

        LeasePolicy.require_party_of_lease(user, lease.tenant_user_id, lease.unit_id)

        # Validation croisée obligatoire
        LeasePolicy.require_cross_validation(user.id, reading.submitted_by_user_id)

        now = datetime.now(timezone.utc)
        if req.action == "approuver":
            reading.status = ReadingStatus.APPROUVE
            reading.validated_by_user_id = user.id
            reading.validated_at = now

            # Déclenche la génération asynchrone de la facture
            from app.tasks.invoice_tasks import generate_invoice_task
            import asyncio
            asyncio.create_task(generate_invoice_task(reading.id, self.db))

        else:  # contester
            reading.status = ReadingStatus.CONTESTE
            reading.validated_by_user_id = user.id
            reading.validated_at = now

        await self.db.flush()
        await self.db.refresh(reading)
        return reading

    async def get_readings_for_lease(
        self, user: User, lease_id: uuid.UUID
    ) -> list[MeterReading]:
        """Retourne les relevés d'un bail (parties concernées uniquement)."""
        lease = await self.lease_repo.get_lease_with_signatures(lease_id)
        if lease is None:
            raise NotFoundError("Bail introuvable.")
        LeasePolicy.require_party_of_lease(user, lease.tenant_user_id, lease.unit_id)
        return await self.meter_repo.get_readings_for_lease(lease_id)

    async def get_reading(
        self, user: User, reading_id: uuid.UUID
    ) -> MeterReading:
        """Récupère un relevé (parties concernées uniquement)."""
        reading = await self.meter_repo.get_by_id(reading_id)
        if reading is None:
            raise NotFoundError("Relevé introuvable.")
        lease = await self.lease_repo.get_lease_with_signatures(reading.lease_id)
        if lease is None:
            raise NotFoundError("Bail associé introuvable.")
        LeasePolicy.require_party_of_lease(user, lease.tenant_user_id, lease.unit_id)
        return reading
