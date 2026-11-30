"""Seeder pour les rôles contextuels (EntityRole)."""
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import EntityType, RoleStatus, RoleType
from app.models.user import EntityRole
from app.seeders.base_seeder import BaseSeeder


class EntityRoleSeeder(BaseSeeder):
    """Seeder pour les rôles contextuels."""

    async def seed(self) -> None:
        """Crée les rôles d'utilisateurs sur les entités."""
        # Vérifier si des rôles existent déjà
        existing = await self.session.execute(select(EntityRole))
        if existing.scalars().first():
            print("[SKIP]  Les rôles contextuels existent déjà, seeding skippé")
            return

        roles = [
            # Alice est bailleur de sa maison
            EntityRole(
                id=uuid.UUID("40000000-0000-0000-0000-000000000001"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),
                entity_type=EntityType.HOUSE,
                entity_id=uuid.UUID("10000000-0000-0000-0000-000000000001"),
                role_type=RoleType.BAILLEUR,
                status=RoleStatus.ACTIF,
            ),
            # Bob est locataire de la Chambre 2
            EntityRole(
                id=uuid.UUID("40000000-0000-0000-0000-000000000002"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000002"),
                entity_type=EntityType.UNIT,
                entity_id=uuid.UUID("20000000-0000-0000-0000-000000000002"),
                role_type=RoleType.LOCATAIRE,
                status=RoleStatus.ACTIF,
            ),
            # Charlie est manager de la maison d'Alice
            EntityRole(
                id=uuid.UUID("40000000-0000-0000-0000-000000000003"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000003"),
                entity_type=EntityType.HOUSE,
                entity_id=uuid.UUID("10000000-0000-0000-0000-000000000001"),
                role_type=RoleType.MANAGER_DELEGUE,
                status=RoleStatus.ACTIF,
            ),
            # Diana est locataire de l'Apt 101
            EntityRole(
                id=uuid.UUID("40000000-0000-0000-0000-000000000004"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000004"),
                entity_type=EntityType.UNIT,
                entity_id=uuid.UUID("20000000-0000-0000-0000-000000000004"),
                role_type=RoleType.LOCATAIRE,
                status=RoleStatus.ACTIF,
            ),
            # Eric est bailleur de son immeuble
            EntityRole(
                id=uuid.UUID("40000000-0000-0000-0000-000000000005"),
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000005"),
                entity_type=EntityType.HOUSE,
                entity_id=uuid.UUID("10000000-0000-0000-0000-000000000002"),
                role_type=RoleType.BAILLEUR,
                status=RoleStatus.ACTIF,
            ),
        ]

        for role in roles:
            self.session.add(role)

        await self.commit()
        print(f"[OK] {len(roles)} rôles contextuels créés")
