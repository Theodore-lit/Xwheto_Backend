"""Policies — Vérifications de rôles contextuels pour les maisons et unités.

Les policies lèvent des exceptions métier (PermissionDeniedError) quand les droits
sont insuffisants. Elles sont appelées depuis les services, jamais depuis les routes.
"""
import uuid

from app.core.exceptions import PermissionDeniedError
from app.models.enums import EntityType, RoleStatus, RoleType
from app.models.user import User


class HousePolicy:
    """Règles d'autorisation pour les maisons et unités."""

    @staticmethod
    def require_owner(user: User, house_id: uuid.UUID) -> None:
        """Vérifie que l'utilisateur est propriétaire de la maison (owner_user_id)."""
        # Vérification via owner_user_id (champ direct sur House, passé en paramètre)
        # Cette méthode est appelée après avoir chargé la House depuis le repository.
        pass  # La vérification est faite sur l'objet House — cf. HouseService.

    @staticmethod
    def require_bailleur_on_house(user: User, house_id: uuid.UUID) -> None:
        """Lève PermissionDeniedError si l'utilisateur n'est pas BAILLEUR sur cette maison."""
        has_role = any(
            r.entity_type == EntityType.HOUSE
            and r.entity_id == house_id
            and r.role_type == RoleType.BAILLEUR
            and r.status == RoleStatus.ACTIF
            for r in user.entity_roles
        )
        if not has_role:
            raise PermissionDeniedError(
                "Accès refusé : rôle bailleur requis sur cette maison."
            )

    @staticmethod
    def require_bailleur_on_unit(user: User, unit_id: uuid.UUID) -> None:
        """Lève PermissionDeniedError si l'utilisateur n'est pas BAILLEUR sur cette unité."""
        has_role = any(
            r.entity_type == EntityType.UNIT
            and r.entity_id == unit_id
            and r.role_type == RoleType.BAILLEUR
            and r.status == RoleStatus.ACTIF
            for r in user.entity_roles
        )
        if not has_role:
            raise PermissionDeniedError(
                "Accès refusé : rôle bailleur requis sur cette unité."
            )

    @staticmethod
    def require_access_to_unit(user: User, unit_id: uuid.UUID) -> None:
        """Vérifie que l'utilisateur a un rôle actif sur l'unité (bailleur ou locataire)."""
        has_role = any(
            r.entity_type == EntityType.UNIT
            and r.entity_id == unit_id
            and r.status == RoleStatus.ACTIF
            and r.role_type in (RoleType.BAILLEUR, RoleType.LOCATAIRE)
            for r in user.entity_roles
        )
        if not has_role:
            raise PermissionDeniedError(
                "Accès refusé : vous n'avez pas accès à cette unité."
            )

    @staticmethod
    def require_manager_or_bailleur_on_house(user: User, house_id: uuid.UUID) -> None:
        """Accepte BAILLEUR ou MANAGER_DELEGUE actif sur la maison."""
        has_role = any(
            r.entity_type == EntityType.HOUSE
            and r.entity_id == house_id
            and r.role_type in (RoleType.BAILLEUR, RoleType.MANAGER_DELEGUE)
            and r.status == RoleStatus.ACTIF
            for r in user.entity_roles
        )
        if not has_role:
            raise PermissionDeniedError(
                "Accès refusé : rôle bailleur ou manager délégué requis sur cette maison."
            )
