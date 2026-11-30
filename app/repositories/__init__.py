"""Package repositories fournissant l'abstraction d'accès aux données."""
from app.repositories.base import BaseRepository
from app.repositories.user_repository import UserRepository

__all__ = [
    "BaseRepository",
    "UserRepository",
]
