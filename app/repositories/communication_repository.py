"""Repository — Annonces, litiges, recommandations IA et préférences de notification."""
import uuid

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.communication import (
    AiRecommendation,
    Announcement,
    AnnouncementRead,
    Dispute,
    DisputeMessage,
    NotificationPreference,
)
from app.models.enums import Channel
from app.repositories.base import BaseRepository


class CommunicationRepository(BaseRepository[Announcement]):
    """Accès base de données pour la communication et les litiges."""

    def __init__(self, db) -> None:
        super().__init__(Announcement, db)

    # --------------------------------------------------------------------------
    # Annonces
    # --------------------------------------------------------------------------
    async def get_announcements_by_house(self, house_id: uuid.UUID) -> list[Announcement]:
        """Récupère les annonces d'une maison."""
        stmt = (
            select(Announcement)
            .where(Announcement.house_id == house_id)
            .order_by(Announcement.created_at.desc())
        )
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def mark_announcement_as_read(self, announcement_id: uuid.UUID, user_id: uuid.UUID) -> AnnouncementRead:
        """Marque une annonce comme lue par un utilisateur."""
        from datetime import datetime, timezone
        stmt = select(AnnouncementRead).where(
            AnnouncementRead.announcement_id == announcement_id,
            AnnouncementRead.user_id == user_id,
        )
        res = await self.db.execute(stmt)
        existing = res.scalar_one_or_none()
        if existing:
            return existing

        read_record = AnnouncementRead(
            announcement_id=announcement_id,
            user_id=user_id,
            read_at=datetime.now(timezone.utc),
        )
        self.db.add(read_record)
        await self.db.flush()
        return read_record

    # --------------------------------------------------------------------------
    # Préférences de notification
    # --------------------------------------------------------------------------
    async def get_user_preferences(self, user_id: uuid.UUID) -> list[NotificationPreference]:
        """Récupère les préférences de notification d'un utilisateur."""
        stmt = select(NotificationPreference).where(NotificationPreference.user_id == user_id)
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def get_preference_for_event(
        self, user_id: uuid.UUID, event_type: str, channel: Channel
    ) -> NotificationPreference | None:
        """Vérifie si un canal spécifique est activé pour un événement."""
        stmt = select(NotificationPreference).where(
            NotificationPreference.user_id == user_id,
            NotificationPreference.event_type == event_type,
            NotificationPreference.channel == channel,
        )
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def set_user_preference(
        self, user_id: uuid.UUID, event_type: str, channel: Channel, enabled: bool
    ) -> NotificationPreference:
        """Crée ou met à jour un paramètre de notification."""
        pref = await self.get_preference_for_event(user_id, event_type, channel)
        if pref:
            pref.enabled = enabled
        else:
            pref = NotificationPreference(
                user_id=user_id,
                event_type=event_type,
                channel=channel,
                enabled=enabled,
            )
            self.db.add(pref)
        await self.db.flush()
        return pref

    # --------------------------------------------------------------------------
    # Litiges
    # --------------------------------------------------------------------------
    async def get_dispute_with_messages(self, dispute_id: uuid.UUID) -> Dispute | None:
        """Récupère un litige avec tous ses messages."""
        stmt = (
            select(Dispute)
            .where(Dispute.id == dispute_id)
            .options(selectinload(Dispute.messages))
        )
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def get_disputes_for_user(self, user_id: uuid.UUID) -> list[Dispute]:
        """Récupère les litiges impliquant un utilisateur (ouvert par lui ou contre lui)."""
        stmt = (
            select(Dispute)
            .where((Dispute.opened_by_user_id == user_id) | (Dispute.against_user_id == user_id))
            .options(selectinload(Dispute.messages))
            .order_by(Dispute.created_at.desc())
        )
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def add_dispute(self, dispute: Dispute) -> Dispute:
        """Enregistre un litige."""
        self.db.add(dispute)
        await self.db.flush()
        await self.db.refresh(dispute)
        return dispute

    async def add_message(self, message: DisputeMessage) -> DisputeMessage:
        """Ajoute un message dans la conversation du litige."""
        self.db.add(message)
        await self.db.flush()
        await self.db.refresh(message)
        return message

    # --------------------------------------------------------------------------
    # Recommandations IA
    # --------------------------------------------------------------------------
    async def add_ai_recommendation(self, recommendation: AiRecommendation) -> AiRecommendation:
        """Persiste une recommandation d'assistant IA."""
        self.db.add(recommendation)
        await self.db.flush()
        await self.db.refresh(recommendation)
        return recommendation

    async def get_ai_recommendations_for_dispute(self, dispute_id: uuid.UUID) -> list[AiRecommendation]:
        """Récupère l'historique des recommandations IA relatives à un litige."""
        stmt = (
            select(AiRecommendation)
            .where(AiRecommendation.dispute_id == dispute_id)
            .order_by(AiRecommendation.generated_at.desc())
        )
        res = await self.db.execute(stmt)
        return list(res.scalars().all())
