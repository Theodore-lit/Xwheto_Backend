"""Classe de base pour les seeders."""
from abc import ABC, abstractmethod
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession


class BaseSeeder(ABC):
    """Classe abstraite pour tous les seeders."""

    def __init__(self, session: AsyncSession):
        """Initialise le seeder avec une session DB."""
        self.session = session

    @abstractmethod
    async def seed(self) -> None:
        """Exécute le seeding. À implémenter par les sous-classes."""
        pass

    async def commit(self) -> None:
        """Commit les changements en base de données."""
        await self.session.commit()
