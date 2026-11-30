"""Repository — Historique des conversations IA Xwétô-Assist."""
import uuid

from sqlalchemy import select

from app.models.communication import AiConversation
from app.repositories.base import BaseRepository


class AiRepository(BaseRepository[AiConversation]):
    """Accès données pour les conversations avec l'IA Xwétô-Assist."""

    def __init__(self, db) -> None:
        super().__init__(AiConversation, db)

    async def get_user_conversations(self, user_id: uuid.UUID, limit: int = 50) -> list[AiConversation]:
        """Historique des échanges d'un utilisateur avec l'assistant."""
        stmt = (
            select(AiConversation)
            .where(AiConversation.user_id == user_id)
            .order_by(AiConversation.created_at.desc())
            .limit(limit)
        )
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def add_conversation(self, conversation: AiConversation) -> AiConversation:
        """Enregistre un échange question-réponse."""
        self.db.add(conversation)
        await self.db.flush()
        await self.db.refresh(conversation)
        return conversation
