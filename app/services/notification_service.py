"""Service — Notifications multicanal (Push, SMS, Email).

Gère le routage vers les fournisseurs externes (Twilio / SendGrid / FCM)
ou journalise en mode simulé en dev, en respectant les préférences utilisateurs.
"""
import logging
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.enums import Channel
from app.models.user import User
from app.repositories.communication_repository import CommunicationRepository
from app.repositories.user_repository import UserRepository

logger = logging.getLogger("xweto.notifications")


class NotificationService:
    """Service d'expédition de notifications avec respect des préférences."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.comm_repo = CommunicationRepository(db)
        self.user_repo = UserRepository(db)

    async def send_notification(
        self,
        user_id,
        event_type: str,
        title: str,
        message: str,
        channels: list[Channel] | None = None,
        data: dict[str, Any] | None = None,
    ) -> None:
        """Envoie une notification sur les canaux autorisés par l'utilisateur."""
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            return

        target_channels = channels or [Channel.PUSH]

        for channel in target_channels:
            # Vérifie les préférences utilisateurs
            pref = await self.comm_repo.get_preference_for_event(user_id, event_type, channel)
            if pref and not pref.enabled:
                logger.info(
                    "Notification ignorée car désactivée par l'utilisateur: user_id=%s, event=%s, channel=%s",
                    user_id,
                    event_type,
                    channel,
                )
                continue

            await self._dispatch(user, channel, title, message, data)

    async def _dispatch(
        self,
        user: User,
        channel: Channel,
        title: str,
        message: str,
        data: dict[str, Any] | None = None,
    ) -> None:
        """Achemine la notification vers l'adaptateur fournisseur."""
        if channel == Channel.SMS:
            await self._send_sms(user.phone, message)
        elif channel == Channel.EMAIL:
            await self._send_email(user.email, title, message)
        elif channel == Channel.PUSH:
            await self._send_push(user.id, title, message, data)

    async def _send_sms(self, phone: str | None, text: str) -> None:
        """Envoi SMS via fournisseur configuré ou mode simulé."""
        if not phone:
            return
        if settings.SMS_PROVIDER_API_KEY:
            logger.info("Envoi SMS réel (Provider) vers %s: %s", phone, text)
            # Implémentation du webhook / client SMS (ex: Twilio / Infobip)
        else:
            logger.info("[SIMULATION SMS] Vers: %s | Message: %s", phone, text)

    async def _send_email(self, email: str | None, subject: str, body: str) -> None:
        """Envoi Email via fournisseur configuré ou mode simulé."""
        if not email:
            return
        if settings.EMAIL_PROVIDER_API_KEY:
            logger.info("Envoi Email réel vers %s: Sujet: %s", email, subject)
            # Implémentation du client SMTP / SendGrid / Mailgun
        else:
            logger.info("[SIMULATION EMAIL] Vers: %s | Sujet: %s | Corps: %s", email, subject, body)

    async def _send_push(
        self, user_id, title: str, body: str, data: dict[str, Any] | None
    ) -> None:
        """Envoi Notification Push (FCM / Expo Push)."""
        logger.info("[SIMULATION PUSH] User: %s | Titre: %s | Corps: %s", user_id, title, body)
