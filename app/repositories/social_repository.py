"""Repository — Contenu social (Posts, Commentaires, Réactions, Modération, Certifications)."""
import uuid
from datetime import datetime, timezone
from typing import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.models.enums import CertificationStatus, ContentType, ModerationStatus
from app.models.post import Certification, Comment, ModerationLog, Post, Reaction
from app.repositories.base import BaseRepository


class SocialRepository(BaseRepository[Post]):
    """Accès aux posts sociaux, modération et certifications bailleur."""

    def __init__(self, db) -> None:
        super().__init__(Post, db)

    # -------------------------------------------------------------------------
    # Posts
    # -------------------------------------------------------------------------
    async def get_published_posts(self, skip: int = 0, limit: int = 50) -> list[Post]:
        """Retourne les posts approuvés pour le feed public."""
        stmt = (
            select(Post)
            .where(Post.status == ModerationStatus.APPROUVE)
            .options(selectinload(Post.comments))
            .order_by(Post.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def get_post_with_comments(self, post_id: uuid.UUID) -> Post | None:
        """Récupère un post avec ses commentaires approuvés."""
        stmt = (
            select(Post)
            .where(Post.id == post_id)
            .options(selectinload(Post.comments))
        )
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def add_comment(self, comment: Comment) -> Comment:
        self.db.add(comment)
        await self.db.flush()
        await self.db.refresh(comment)
        return comment

    async def toggle_reaction(self, post_id: uuid.UUID, user_id: uuid.UUID, reaction_type: str = "like") -> bool:
        """Ajoute ou supprime une réaction (toggle). Retourne True si ajoutée, False si supprimée."""
        stmt = select(Reaction).where(
            Reaction.post_id == post_id,
            Reaction.user_id == user_id,
            Reaction.type == reaction_type,
        )
        res = await self.db.execute(stmt)
        existing = res.scalar_one_or_none()
        if existing:
            await self.db.delete(existing)
            await self.db.flush()
            return False
        else:
            rx = Reaction(post_id=post_id, user_id=user_id, type=reaction_type)
            self.db.add(rx)
            await self.db.flush()
            return True

    # -------------------------------------------------------------------------
    # Modération
    # -------------------------------------------------------------------------
    async def get_pending_moderations(self, limit: int = 50) -> list[Post]:
        """Posts en attente de modération."""
        stmt = (
            select(Post)
            .where(Post.status == ModerationStatus.EN_ATTENTE)
            .order_by(Post.created_at.asc())
            .limit(limit)
        )
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def add_moderation_log(self, log: ModerationLog) -> ModerationLog:
        self.db.add(log)
        await self.db.flush()
        await self.db.refresh(log)
        return log

    # -------------------------------------------------------------------------
    # Certifications (Paire Propriétaire - Maison)
    # -------------------------------------------------------------------------
    async def get_certification(self, owner_user_id: uuid.UUID, house_id: uuid.UUID) -> Certification | None:
        stmt = select(Certification).where(
            Certification.owner_user_id == owner_user_id,
            Certification.house_id == house_id,
        )
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def add_certification(self, cert: Certification) -> Certification:
        self.db.add(cert)
        await self.db.flush()
        await self.db.refresh(cert)
        return cert

    async def list_pending_certifications(self) -> list[Certification]:
        stmt = select(Certification).where(Certification.status == CertificationStatus.SUGGEREE)
        res = await self.db.execute(stmt)
        return list(res.scalars().all())
