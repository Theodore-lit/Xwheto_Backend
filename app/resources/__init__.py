"""Package resources contenant les schémas de sérialisation des réponses HTTP (DTOs Out)."""
from app.resources.auth import OtpSentResource, TokenResource
from app.resources.user import EntityRoleResource, UserResource

__all__ = [
    "EntityRoleResource",
    "UserResource",
    "TokenResource",
    "OtpSentResource",
]
