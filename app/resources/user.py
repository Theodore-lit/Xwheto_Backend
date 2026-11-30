"""Ressources de sérialisation des utilisateurs et rôles contextuels (DTOs Out)."""
from datetime import datetime
from typing import Any
import uuid

from pydantic import BaseModel, ConfigDict

from app.models.enums import EntityType, RoleStatus, RoleType, UserStatus


class EntityRoleResource(BaseModel):
    """Rôle contextuel attribué à un utilisateur sur une entité spécifique."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    entity_type: EntityType
    entity_id: uuid.UUID
    role_type: RoleType
    status: RoleStatus
    created_at: datetime


class UserResource(BaseModel):
    """Représentation publique sécurisée d'un profil utilisateur."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    phone: str | None = None
    email: str | None = None
    full_name: str
    photo_url: str | None = None
    preferred_language: str
    profile_completed: bool
    status: UserStatus
    phone_verified: bool = False
    email_verified: bool = False
    created_at: datetime
    roles: list[EntityRoleResource] = []


def to_user_resource(user: Any) -> UserResource:
    """Helper transformant une entité ORM User en ressource Pydantic UserResource."""
    roles = []
    try:
        # Vérifie si la relation a été préchargée pour éviter MissingGreenlet
        user_roles = getattr(user, "entity_roles", None)
        if user_roles is not None:
            for r in user_roles:
                roles.append(EntityRoleResource.model_validate(r))
    except Exception:
        roles = []

    return UserResource(
        id=user.id,
        phone=user.phone,
        email=user.email,
        full_name=user.full_name,
        photo_url=user.photo_url,
        preferred_language=user.preferred_language,
        profile_completed=user.profile_completed,
        status=user.status,
        phone_verified=user.phone_verified_at is not None,
        email_verified=user.email_verified_at is not None,
        created_at=user.created_at,
        roles=roles,
    )
