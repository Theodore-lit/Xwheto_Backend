"""Seeder pour les utilisateurs."""
import uuid
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.models.enums import UserStatus
from app.models.user import User
from app.seeders.base_seeder import BaseSeeder


class UserSeeder(BaseSeeder):
    """Seeder pour créer des utilisateurs de test."""

    async def seed(self) -> None:
        """Crée les utilisateurs de test."""
        # Vérifier si des utilisateurs existent déjà
        from sqlalchemy import select

        existing = await self.session.execute(select(User))
        if existing.scalars().first():
            print("[SKIP]  Les utilisateurs existent déjà, seeding skippé")
            return

        users = [
            User(
                id=uuid.UUID("00000000-0000-0000-0000-000000000001"),
                full_name="Alice Bailleur",
                email="alice@example.com",
                phone="+22899999991",
                password_hash=get_password_hash("password123"),
                preferred_language="fr",
                profile_completed=True,
                phone_verified_at=datetime.now(timezone.utc),
                email_verified_at=datetime.now(timezone.utc),
                status=UserStatus.ACTIF,
            ),
            User(
                id=uuid.UUID("00000000-0000-0000-0000-000000000002"),
                full_name="Bob Locataire",
                email="bob@example.com",
                phone="+22899999992",
                password_hash=get_password_hash("password123"),
                preferred_language="fr",
                profile_completed=True,
                phone_verified_at=datetime.now(timezone.utc),
                email_verified_at=datetime.now(timezone.utc),
                status=UserStatus.ACTIF,
            ),
            User(
                id=uuid.UUID("00000000-0000-0000-0000-000000000003"),
                full_name="Charlie Manager",
                email="charlie@example.com",
                phone="+22899999993",
                password_hash=get_password_hash("password123"),
                preferred_language="fr",
                profile_completed=True,
                phone_verified_at=datetime.now(timezone.utc),
                email_verified_at=datetime.now(timezone.utc),
                status=UserStatus.ACTIF,
            ),
            User(
                id=uuid.UUID("00000000-0000-0000-0000-000000000004"),
                full_name="Diana Locataire",
                email="diana@example.com",
                phone="+22899999994",
                password_hash=get_password_hash("password123"),
                preferred_language="fr",
                profile_completed=True,
                phone_verified_at=datetime.now(timezone.utc),
                email_verified_at=datetime.now(timezone.utc),
                status=UserStatus.ACTIF,
            ),
            User(
                id=uuid.UUID("00000000-0000-0000-0000-000000000005"),
                full_name="Eric Bailleur",
                email="eric@example.com",
                phone="+22899999995",
                password_hash=get_password_hash("password123"),
                preferred_language="fr",
                profile_completed=True,
                phone_verified_at=datetime.now(timezone.utc),
                email_verified_at=datetime.now(timezone.utc),
                status=UserStatus.ACTIF,
            ),
        ]

        for user in users:
            self.session.add(user)

        await self.commit()
        print(f"[OK] {len(users)} utilisateurs créés")
