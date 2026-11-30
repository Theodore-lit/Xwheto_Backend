"""Service — Synchronisation offline par lot (Module M).

Idempotence par client_request_id, horodatage serveur et résolution de conflits.
"""
import uuid
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.admin import SyncLog
from app.models.enums import MeterType, ReadingStatus, TurnStatus
from app.models.meter_reading import MeterReading
from app.models.user import User
from app.repositories.sync_repository import SyncRepository
from app.requests.payments import BatchSyncRequest
from app.resources.payment import BatchSyncResource, SyncResultItem


class SyncService:
    """Traitement des lots d'opérations hors-ligne."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.sync_repo = SyncRepository(db)

    async def process_batch_sync(self, user: User, req: BatchSyncRequest) -> BatchSyncResource:
        """Applique les changements hors-ligne envoyés par l'application mobile."""
        results: list[SyncResultItem] = []
        synced_count = 0

        for item in req.items:
            now = datetime.now(timezone.utc)

            # Vérification de l'idempotence via client_request_id
            existing_log = await self.sync_repo.get_by_client_request_id(item.client_request_id)
            if existing_log:
                results.append(
                    SyncResultItem(
                        client_request_id=item.client_request_id,
                        entity_type=item.entity_type,
                        status="ignored_duplicate",
                        server_entity_id=existing_log.entity_id,
                        server_timestamp=existing_log.server_timestamp,
                    )
                )
                continue

            server_entity_id = None
            conflict_res = "none"

            # Application selon l'entité
            if item.entity_type == "MeterReading":
                payload = item.payload
                reading = MeterReading(
                    unit_id=uuid.UUID(payload["unit_id"]),
                    lease_id=uuid.UUID(payload["lease_id"]),
                    type=MeterType(payload["type"]),
                    value=Decimal(str(payload["value"])),
                    photo_url=payload.get("photo_url", ""),
                    submitted_by_user_id=user.id,
                    status=ReadingStatus.EN_ATTENTE,
                    client_request_id=item.client_request_id,
                )
                self.db.add(reading)
                await self.db.flush()
                server_entity_id = reading.id
                synced_count += 1

            elif item.entity_type == "CleaningTurn":
                payload = item.payload
                from app.models.contribution import CleaningTurn
                turn = await self.db.get(CleaningTurn, uuid.UUID(payload["turn_id"]))
                if turn:
                    turn.status = TurnStatus.FAIT
                    turn.completed_by_user_id = user.id
                    turn.completed_at = now
                    turn.photo_url = payload.get("photo_url")
                    server_entity_id = turn.id
                    synced_count += 1

            # Log de synchronisation
            sync_log = SyncLog(
                user_id=user.id,
                entity_type=item.entity_type,
                entity_id=server_entity_id,
                client_request_id=item.client_request_id,
                client_timestamp=item.client_timestamp,
                server_timestamp=now,
                conflict_resolution=conflict_res,
                synced_at=now,
            )
            await self.sync_repo.add_sync_log(sync_log)

            results.append(
                SyncResultItem(
                    client_request_id=item.client_request_id,
                    entity_type=item.entity_type,
                    status="synced",
                    server_entity_id=server_entity_id,
                    server_timestamp=now,
                )
            )

        return BatchSyncResource(synced_count=synced_count, results=results)
