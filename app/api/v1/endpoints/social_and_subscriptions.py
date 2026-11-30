"""Endpoints API v1 — Social, Modération, Certifications et Abonnements."""
import uuid

from fastapi import APIRouter, Depends, status

from app.api.v1.dependencies import (
    get_certification_service,
    get_current_user,
    get_moderation_service,
    get_social_repository,
    get_subscription_repository,
    get_subscription_service,
    require_admin_user,
)
from app.models.user import User
from app.repositories.social_repository import SocialRepository
from app.repositories.subscription_repository import SubscriptionRepository
from app.requests.admin import (
    AddCommentRequest,
    CreatePostRequest,
    ModerateContentRequest,
    SubscribePlanRequest,
    SuggestCertificationRequest,
)
from app.resources.admin import (
    CertificationResource,
    CommentResource,
    PostResource,
    SubscriptionPlanResource,
    SubscriptionResource,
)
from app.services.moderation_service import CertificationService, ModerationService
from app.services.subscription_service import SubscriptionService

router = APIRouter()


# -----------------------------------------------------------------------------
# Posts & Feed Social (Module J)
# -----------------------------------------------------------------------------

@router.get(
    "/posts",
    response_model=list[PostResource],
    summary="Lister les annonces et posts publiés",
)
async def list_posts(
    skip: int = 0,
    limit: int = 50,
    social_repo: SocialRepository = Depends(get_social_repository),
) -> list[PostResource]:
    posts = await social_repo.get_published_posts(skip=skip, limit=limit)
    return [PostResource.model_validate(p) for p in posts]


@router.post(
    "/posts",
    response_model=PostResource,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un post / annonce",
)
async def create_post(
    payload: CreatePostRequest,
    current_user: User = Depends(get_current_user),
    service: ModerationService = Depends(get_moderation_service),
) -> PostResource:
    post = await service.create_post(current_user, payload)
    return PostResource.model_validate(post)


@router.post(
    "/posts/{post_id}/comments",
    response_model=CommentResource,
    status_code=status.HTTP_201_CREATED,
    summary="Ajouter un commentaire",
)
async def add_comment(
    post_id: uuid.UUID,
    payload: AddCommentRequest,
    current_user: User = Depends(get_current_user),
    service: ModerationService = Depends(get_moderation_service),
) -> CommentResource:
    comment = await service.add_comment(current_user, post_id, payload)
    return CommentResource.model_validate(comment)


@router.post(
    "/posts/{post_id}/react",
    summary="Réagir à un post (Like toggle)",
)
async def toggle_reaction(
    post_id: uuid.UUID,
    reaction_type: str = "like",
    current_user: User = Depends(get_current_user),
    social_repo: SocialRepository = Depends(get_social_repository),
) -> dict:
    added = await social_repo.toggle_reaction(post_id, current_user.id, reaction_type)
    return {"reacted": added}


# -----------------------------------------------------------------------------
# Modération & Certifications (Admin)
# -----------------------------------------------------------------------------

@router.post(
    "/admin/moderate",
    summary="Décision de modération sur un contenu (Admin)",
)
async def moderate_content(
    payload: ModerateContentRequest,
    admin_user: User = Depends(require_admin_user),
    service: ModerationService = Depends(get_moderation_service),
) -> dict:
    log = await service.moderate_content(admin_user, payload)
    return {"success": True, "log_id": str(log.id), "decision": log.decision.value}


@router.post(
    "/certifications/suggest",
    response_model=CertificationResource,
    status_code=status.HTTP_201_CREATED,
    summary="Demander la certification d'une maison",
)
async def suggest_certification(
    payload: SuggestCertificationRequest,
    current_user: User = Depends(get_current_user),
    service: CertificationService = Depends(get_certification_service),
) -> CertificationResource:
    cert = await service.suggest_certification(current_user, payload)
    return CertificationResource.model_validate(cert)


@router.post(
    "/admin/certifications/{cert_id}/validate",
    response_model=CertificationResource,
    summary="Valider ou rejeter la certification d'un bien (Admin)",
)
async def validate_certification(
    cert_id: uuid.UUID,
    approve: bool = True,
    admin_user: User = Depends(require_admin_user),
    service: CertificationService = Depends(get_certification_service),
) -> CertificationResource:
    cert = await service.validate_certification(admin_user, cert_id, approve)
    return CertificationResource.model_validate(cert)


# -----------------------------------------------------------------------------
# Abonnements (Module K)
# -----------------------------------------------------------------------------

@router.get(
    "/subscriptions/plans",
    response_model=list[SubscriptionPlanResource],
    summary="Lister les plans d'abonnement disponibles",
)
async def list_subscription_plans(
    sub_repo: SubscriptionRepository = Depends(get_subscription_repository),
) -> list[SubscriptionPlanResource]:
    plans = await sub_repo.get_active_plans()
    return [SubscriptionPlanResource.model_validate(p) for p in plans]


@router.post(
    "/subscriptions/subscribe",
    response_model=SubscriptionResource,
    status_code=status.HTTP_201_CREATED,
    summary="Souscrire à un plan d'abonnement",
)
async def subscribe_to_plan(
    payload: SubscribePlanRequest,
    current_user: User = Depends(get_current_user),
    service: SubscriptionService = Depends(get_subscription_service),
) -> SubscriptionResource:
    sub = await service.subscribe(current_user, payload)
    return SubscriptionResource.model_validate(sub)
