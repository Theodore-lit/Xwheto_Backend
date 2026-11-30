"""Policies — Vérifications de rôles contextuels pour les baux.

Toute la logique d'autorisation liée aux baux est centralisée ici.
Appelé depuis les services, jamais depuis les routes.
"""
import uuid

from app.core.exceptions import PermissionDeniedError
from app.models.enums import EntityType, RoleStatus, RoleType
from app.models.user import User


class LeasePolicy:
    """Règles d'autorisation pour les baux."""

    @staticmethod
    def require_tenant_of_lease(user: User, tenant_user_id: uuid.UUID) -> None:
        """Lève PermissionDeniedError si l'utilisateur n'est pas le locataire du bail."""
        if user.id != tenant_user_id:
            raise PermissionDeniedError(
                "Accès refusé : vous n'êtes pas le locataire de ce bail."
            )

    @staticmethod
    def require_party_of_lease(
        user: User,
        tenant_user_id: uuid.UUID,
        unit_id: uuid.UUID,
    ) -> None:
        """Vérifie que l'utilisateur est partie prenante du bail (locataire ou bailleur sur l'unité)."""
        is_tenant = user.id == tenant_user_id
        is_bailleur = any(
            r.entity_type == EntityType.UNIT
            and r.entity_id == unit_id
            and r.role_type in (RoleType.BAILLEUR, RoleType.MANAGER_DELEGUE)
            and r.status == RoleStatus.ACTIF
            for r in user.entity_roles
        )
        if not (is_tenant or is_bailleur):
            raise PermissionDeniedError(
                "Accès refusé : vous n'êtes pas partie prenante de ce bail."
            )

    @staticmethod
    def require_bailleur_on_unit(user: User, unit_id: uuid.UUID) -> None:
        """Lève PermissionDeniedError si l'utilisateur n'est pas BAILLEUR sur l'unité du bail."""
        has_role = any(
            r.entity_type == EntityType.UNIT
            and r.entity_id == unit_id
            and r.role_type in (RoleType.BAILLEUR, RoleType.MANAGER_DELEGUE)
            and r.status == RoleStatus.ACTIF
            for r in user.entity_roles
        )
        if not has_role:
            raise PermissionDeniedError(
                "Accès refusé : rôle bailleur requis pour cette action."
            )

    @staticmethod
    def require_not_already_signed(user: User, signers_ids: list[uuid.UUID]) -> None:
        """Lève PermissionDeniedError si l'utilisateur a déjà signé ce bail."""
        if user.id in signers_ids:
            raise PermissionDeniedError("Vous avez déjà signé ce bail.")

    @staticmethod
    def require_cross_validation(
        reviewer_user_id: uuid.UUID, submitter_user_id: uuid.UUID
    ) -> None:
        """Lève PermissionDeniedError si le validateur est aussi l'auteur de la saisie."""
        if reviewer_user_id == submitter_user_id:
            raise PermissionDeniedError(
                "Validation croisée obligatoire : vous ne pouvez pas valider "
                "votre propre relevé de compteur."
            )
