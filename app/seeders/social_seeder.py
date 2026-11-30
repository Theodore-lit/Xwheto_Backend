"""Seeder pour les posts et réactions sociales."""
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import ContentType, ModerationStatus, PostType, CertificationStatus
from app.models.post import Post, Comment, Reaction, ModerationLog, Certification
from app.seeders.base_seeder import BaseSeeder


class SocialSeeder(BaseSeeder):
    """Seeder pour les posts sociaux."""

    async def seed(self) -> None:
        """Crée les posts et interactions sociales."""
        # Vérifier si des posts existent
        existing = await self.session.execute(select(Post))
        if existing.scalars().first():
            print("[SKIP] Les posts sociaux existent déjà, seeding skippé")
            return

        now = datetime.now(timezone.utc)

        # Créer les posts
        posts = [
            Post(
                id=uuid.UUID("5a000000-0000-0000-0000-000000000001"),
                author_user_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),  # Alice
                type=PostType.ANNONCE,
                house_id=uuid.UUID("10000000-0000-0000-0000-000000000001"),
                title="Villa Alice disponible - Cocody",
                description="Bienvenue sur Xwétô ! Chambre moderne disponible à la location.",
                media_urls=["https://via.placeholder.com/image?text=Villa+Cocody"],
                status=ModerationStatus.APPROUVE,
            ),
            Post(
                id=uuid.UUID("5a000000-0000-0000-0000-000000000002"),
                author_user_id=uuid.UUID("00000000-0000-0000-0000-000000000002"),  # Bob
                type=PostType.ARTICLE,
                title="Conseil : Vérifier l'état des lieux avant emménager",
                description="Article informatif sur les bonnes pratiques de location",
                status=ModerationStatus.APPROUVE,
            ),
            Post(
                id=uuid.UUID("5a000000-0000-0000-0000-000000000003"),
                author_user_id=uuid.UUID("00000000-0000-0000-0000-000000000005"),  # Eric
                type=PostType.REEL,
                house_id=uuid.UUID("10000000-0000-0000-0000-000000000002"),
                title="Visite de l'Immeuble Plateau",
                description="Découvrez nos derniers biens en vidéo",
                media_urls=["https://via.placeholder.com/video?text=Story"],
                status=ModerationStatus.EN_ATTENTE,
            ),
        ]

        for post in posts:
            self.session.add(post)

        # Créer les commentaires
        comments = [
            Comment(
                id=uuid.UUID("5b000000-0000-0000-0000-000000000001"),
                post_id=uuid.UUID("5a000000-0000-0000-0000-000000000001"),
                author_user_id=uuid.UUID("00000000-0000-0000-0000-000000000002"),  # Bob
                content="Excellent, les photos sont magnifiques !",
                status=ModerationStatus.APPROUVE,
            ),
            Comment(
                id=uuid.UUID("5b000000-0000-0000-0000-000000000002"),
                post_id=uuid.UUID("5a000000-0000-0000-0000-000000000001"),
                author_user_id=uuid.UUID("00000000-0000-0000-0000-000000000004"),  # Diana
                content="Merci pour cette initiative !",
                status=ModerationStatus.APPROUVE,
            ),
            Comment(
                id=uuid.UUID("5b000000-0000-0000-0000-000000000003"),
                post_id=uuid.UUID("5a000000-0000-0000-0000-000000000002"),
                author_user_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),  # Alice
                content="Excellente recommandation, Bob !",
                status=ModerationStatus.APPROUVE,
            ),
        ]

        for comment in comments:
            self.session.add(comment)

        # Créer les réactions
        reactions = [
            Reaction(
                id=uuid.UUID("5c000000-0000-0000-0000-000000000001"),
                post_id=uuid.UUID("5a000000-0000-0000-0000-000000000001"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000003"),  # Charlie
                type="like",
            ),
            Reaction(
                id=uuid.UUID("5c000000-0000-0000-0000-000000000002"),
                post_id=uuid.UUID("5a000000-0000-0000-0000-000000000001"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000004"),  # Diana
                type="like",
            ),
            Reaction(
                id=uuid.UUID("5c000000-0000-0000-0000-000000000003"),
                post_id=uuid.UUID("5a000000-0000-0000-0000-000000000002"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),  # Alice
                type="like",
            ),
        ]

        for reaction in reactions:
            self.session.add(reaction)

        # Créer les logs de modération
        logs = [
            ModerationLog(
                id=uuid.UUID("5d000000-0000-0000-0000-000000000001"),
                content_type=ContentType.POST,
                content_id=uuid.UUID("5a000000-0000-0000-0000-000000000001"),
                moderator_id=None,  # Modération automatique
                decision=ModerationStatus.APPROUVE,
                decided_at=now - timedelta(days=10),
            ),
        ]

        for log in logs:
            self.session.add(log)

        # Créer les certifications
        certifications = [
            Certification(
                id=uuid.UUID("5e000000-0000-0000-0000-000000000001"),
                owner_user_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),  # Alice
                house_id=uuid.UUID("10000000-0000-0000-0000-000000000001"),
                status=CertificationStatus.VALIDEE,
                suggested_at=now - timedelta(days=20),
                validated_by_admin_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),  # Alice (auto)
                validated_at=now - timedelta(days=15),
            ),
            Certification(
                id=uuid.UUID("5e000000-0000-0000-0000-000000000002"),
                owner_user_id=uuid.UUID("00000000-0000-0000-0000-000000000005"),  # Eric
                house_id=uuid.UUID("10000000-0000-0000-0000-000000000002"),
                status=CertificationStatus.SUGGEREE,
                suggested_at=now - timedelta(days=5),
            ),
        ]

        for cert in certifications:
            self.session.add(cert)

        await self.commit()
        print(
            f"[OK] {len(posts)} posts, {len(comments)} commentaires, {len(reactions)} réactions, "
            f"{len(logs)} logs de modération et {len(certifications)} certifications créés"
        )
