"""Service — Modération de contenu et certifications bailleur/maison."""
import uuid
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError
from app.models.enums import AdminRoleType, CertificationStatus, ContentType, ModerationStatus
from app.models.post import Certification, Comment, ModerationLog, Post
from app.models.user import User
from app.repositories.admin_repository import AdminRepository
from app.repositories.house_repository import HouseRepository
from app.repositories.social_repository import SocialRepository
from app.requests.admin import AddCommentRequest, CreatePostRequest, ModerateContentRequest, SuggestCertificationRequest


class ModerationService:
    """Gestion de la création de contenu et de la modération administrative."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.social_repo = SocialRepository(db)
        self.admin_repo = AdminRepository(db)

    async def create_post(self, user: User, req: CreatePostRequest) -> Post:
        """Crée un post public (en attente de modération ou auto-approuvé selon les règles)."""
        post = Post(
            author_user_id=user.id,
            type=req.type,
            house_id=req.house_id,
            unit_id=req.unit_id,
            title=req.title,
            description=req.description,
            price=req.price,
            media_urls=req.media_urls,
            status=ModerationStatus.APPROUVE,  # MVP: publication directe avec modération a posteriori
        )
        return await self.social_repo.add(post)

    async def add_comment(self, user: User, post_id: uuid.UUID, req: AddCommentRequest) -> Comment:
        post = await self.social_repo.get_by_id(post_id)
        if not post:
            raise NotFoundError("Post introuvable.")

        comment = Comment(
            post_id=post_id,
            author_user_id=user.id,
            content=req.content,
            status=ModerationStatus.APPROUVE,
        )
        return await self.social_repo.add_comment(comment)

    async def moderate_content(self, admin_user: User, req: ModerateContentRequest) -> ModerationLog:
        """Applique une décision de modération (réservé aux admins / modérateurs)."""
        admin_role = await self.admin_repo.get_admin_role(admin_user.id)
        if not admin_role or admin_role.role not in (AdminRoleType.SUPER_ADMIN, AdminRoleType.MODERATEUR):
            raise PermissionDeniedError("Rôle modérateur requis pour cette action.")

        now = datetime.now(timezone.utc)
        if req.content_type == ContentType.POST:
            post = await self.social_repo.get_by_id(req.content_id)
            if not post:
                raise NotFoundError("Post introuvable.")
            post.status = req.decision

        elif req.content_type == ContentType.COMMENT:
            comment = await self.db.get(Comment, req.content_id)
            if not comment:
                raise NotFoundError("Commentaire introuvable.")
            comment.status = req.decision

        log = ModerationLog(
            content_type=req.content_type,
            content_id=req.content_id,
            moderator_id=admin_user.id,
            decision=req.decision,
            reason=req.reason,
            decided_at=now,
        )
        return await self.social_repo.add_moderation_log(log)


class CertificationService:
    """Gestion des certifications de biens (paire bailleur-maison US14.12)."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.social_repo = SocialRepository(db)
        self.house_repo = HouseRepository(db)
        self.admin_repo = AdminRepository(db)

    async def suggest_certification(self, user: User, req: SuggestCertificationRequest) -> Certification:
        """Le bailleur suggère / demande la certification de sa maison."""
        house = await self.house_repo.get_by_id(req.house_id)
        if not house or house.owner_user_id != user.id:
            raise PermissionDeniedError("Vous devez être le propriétaire de la maison pour demander une certification.")

        existing = await self.social_repo.get_certification(user.id, req.house_id)
        if existing:
            return existing

        cert = Certification(
            owner_user_id=user.id,
            house_id=req.house_id,
            status=CertificationStatus.SUGGEREE,
            suggested_at=datetime.now(timezone.utc),
        )
        return await self.social_repo.add_certification(cert)

    async def validate_certification(self, admin_user: User, cert_id: uuid.UUID, approve: bool) -> Certification:
        """Validation administrative de la certification d'un bien."""
        admin_role = await self.admin_repo.get_admin_role(admin_user.id)
        if not admin_role:
            raise PermissionDeniedError("Accès administrateur requis.")

        cert = await self.db.get(Certification, cert_id)
        if not cert:
            raise NotFoundError("Demande de certification introuvable.")

        cert.status = CertificationStatus.VALIDEE if approve else CertificationStatus.REJETEE
        cert.validated_by_admin_id = admin_user.id
        cert.validated_at = datetime.now(timezone.utc)
        await self.db.flush()
        return cert
