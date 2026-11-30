"""Seeder pour les annonces et notifications."""
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import Channel, Urgency, DisputeStatus, DisputeObjectType
from app.models.communication import Announcement, AnnouncementRead, NotificationPreference, Dispute, DisputeMessage
from app.seeders.base_seeder import BaseSeeder


class CommunicationSeeder(BaseSeeder):
    """Seeder pour les annonces et préférences de notification."""

    async def seed(self) -> None:
        """Crée les annonces et préférences."""
        # Vérifier si des annonces existent
        existing = await self.session.execute(select(Announcement))
        if existing.scalars().first():
            print("[SKIP] Les annonces existent déjà, seeding skippé")
            return

        now = datetime.now(timezone.utc)

        # Créer les annonces
        announcements = [
            Announcement(
                id=uuid.UUID("a0000000-0000-0000-0000-000000000001"),
                house_id=uuid.UUID("10000000-0000-0000-0000-000000000001"),
                author_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),  # Alice
                title="Maintenance préventive - Électricité",
                content="Une maintenance préventive de l'électricité sera effectuée le 15 novembre. Merci de prévoir votre absence.",
                urgency=Urgency.NORMAL,
                channels=["push", "email"],
            ),
            Announcement(
                id=uuid.UUID("a0000000-0000-0000-0000-000000000002"),
                house_id=uuid.UUID("10000000-0000-0000-0000-000000000002"),
                author_id=uuid.UUID("00000000-0000-0000-0000-000000000005"),  # Eric
                title="Fermeture temporaire de l'eau",
                content="L'eau sera coupée le 20 novembre de 8h à 17h pour des réparations.",
                urgency=Urgency.URGENT,
                channels=["push", "sms", "email"],
            ),
            Announcement(
                id=uuid.UUID("a0000000-0000-0000-0000-000000000003"),
                house_id=uuid.UUID("10000000-0000-0000-0000-000000000001"),
                author_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),  # Alice
                title="Nettoyage des parties communes",
                content="Rappel : le nettoyage des parties communes aura lieu le samedi 16 novembre.",
                urgency=Urgency.NORMAL,
                channels=["push"],
            ),
        ]

        for announcement in announcements:
            self.session.add(announcement)

        # Créer les lectures d'annonces
        reads = [
            AnnouncementRead(
                id=uuid.UUID("b0000000-0000-0000-0000-000000000001"),
                announcement_id=uuid.UUID("a0000000-0000-0000-0000-000000000001"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000002"),  # Bob a lu
                read_at=now - timedelta(days=4),
            ),
            AnnouncementRead(
                id=uuid.UUID("b0000000-0000-0000-0000-000000000002"),
                announcement_id=uuid.UUID("a0000000-0000-0000-0000-000000000002"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000004"),  # Diana a lu
                read_at=now - timedelta(days=1),
            ),
        ]

        for read in reads:
            self.session.add(read)

        # Créer les préférences de notification
        preferences = [
            NotificationPreference(
                id=uuid.UUID("c0000000-0000-0000-0000-000000000001"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),
                event_type="paiement",
                channel=Channel.PUSH,
                enabled=True,
            ),
            NotificationPreference(
                id=uuid.UUID("c0000000-0000-0000-0000-000000000002"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),
                event_type="annonce",
                channel=Channel.EMAIL,
                enabled=True,
            ),
            NotificationPreference(
                id=uuid.UUID("c0000000-0000-0000-0000-000000000003"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000002"),
                event_type="paiement",
                channel=Channel.SMS,
                enabled=True,
            ),
            NotificationPreference(
                id=uuid.UUID("c0000000-0000-0000-0000-000000000004"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000004"),
                event_type="annonce",
                channel=Channel.PUSH,
                enabled=True,
            ),
        ]

        for pref in preferences:
            self.session.add(pref)

        # Créer les litiges
        disputes = [
            Dispute(
                id=uuid.UUID("d1000000-0000-0000-0000-000000000001"),
                related_object_type=DisputeObjectType.METER_READING,
                related_object_id=uuid.UUID("d0000000-0000-0000-0000-000000000001"),
                opened_by_user_id=uuid.UUID("00000000-0000-0000-0000-000000000002"),  # Bob
                against_user_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),  # Alice
                reason="Le relevé d'électricité semble incorrect, valeur trop élevée",
                evidence_url="https://via.placeholder.com/photo?text=Meter+Proof",
                status=DisputeStatus.EN_DISCUSSION,
            ),
        ]

        for dispute in disputes:
            self.session.add(dispute)

        # Créer les messages de litige
        messages = [
            DisputeMessage(
                id=uuid.UUID("d2000000-0000-0000-0000-000000000001"),
                dispute_id=uuid.UUID("d1000000-0000-0000-0000-000000000001"),
                author_id=uuid.UUID("00000000-0000-0000-0000-000000000002"),  # Bob
                message="Je pense qu'il y a une erreur, la valeur est trop élevée par rapport à l'année précédente.",
            ),
            DisputeMessage(
                id=uuid.UUID("d2000000-0000-0000-0000-000000000002"),
                dispute_id=uuid.UUID("d1000000-0000-0000-0000-000000000001"),
                author_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),  # Alice
                message="Vous avez raison, je vais vérifier le compteur. Attendez mon retour demain.",
            ),
        ]

        for message in messages:
            self.session.add(message)

        await self.commit()
        print(
            f"[OK] {len(announcements)} annonces, {len(reads)} lectures, "
            f"{len(preferences)} préférences et {len(disputes)} litiges créés"
        )
