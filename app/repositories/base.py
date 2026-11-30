"""Classe de base générique pour les repositories SQLAlchemy 2.0 (AsyncIO)."""
from typing import Any, Generic, Sequence, Type, TypeVar
import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """Repository générique fournissant les opérations fondamentales de persistance."""

    def __init__(self, model: Type[ModelType], db: AsyncSession) -> None:
        self.model = model
        self.db = db

    async def get_by_id(self, id_: uuid.UUID | str | int) -> ModelType | None:
        """Récupère une entité par sa clé primaire."""
        return await self.db.get(self.model, id_)

    async def get_all(
        self,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> Sequence[ModelType]:
        """Récupère une liste paginée d'entités."""
        stmt = select(self.model).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def count(self) -> int:
        """Compte le nombre total d'entités dans la table."""
        stmt = select(func.count()).select_from(self.model)
        result = await self.db.execute(stmt)
        return result.scalar_one()

    async def add(self, instance: ModelType) -> ModelType:
        """Ajoute une nouvelle entité à la session et la synchronise."""
        self.db.add(instance)
        await self.db.flush()
        await self.db.refresh(instance)
        return instance

    async def update(
        self, instance: ModelType, update_data: dict[str, Any]
    ) -> ModelType:
        """Met à jour les attributs d'une entité existante."""
        for field, value in update_data.items():
            if hasattr(instance, field) and value is not None:
                setattr(instance, field, value)
        await self.db.flush()
        await self.db.refresh(instance)
        return instance

    async def delete(self, instance: ModelType) -> None:
        """Supprime une entité de la base de données."""
        await self.db.delete(instance)
        await self.db.flush()
