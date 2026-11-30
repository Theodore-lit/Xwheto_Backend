"""Endpoints API v1 — Notifications et annonces."""
import uuid

from fastapi import APIRouter, Depends, status

from app.api.v1.dependencies import (
    get_communication_repository,
    get_current_user,
    get_notification_service,
)
from app.models.communication import Announcement
from app.models.user import User
from app.repositories.communication_repository import CommunicationRepository
from app.requests.communication import (
    CreateAnnouncementRequest,
    UpdateNotificationPreferenceRequest,
)
from app.resources.communication import (
    AnnouncementResource,
    NotificationPreferenceResource,
)
from app.services.notification_service import NotificationService

router = APIRouter()


@router.post(
    "/announcements",
    response_model=AnnouncementResource,
    status_code=status.HTTP_201_CREATED,
    summary="Publier une annonce dans une maison",
    description="Diffuse une annonce urgente ou informative à tous les résidents.",
)
async def create_announcement(
    payload: CreateAnnouncementRequest,
    current_user: User = Depends(get_current_user),
    comm_repo: CommunicationRepository = Depends(get_communication_repository),
) -> AnnouncementResource:
    announcement = Announcement(
        house_id=payload.house_id,
        author_id=current_user.id,
        title=payload.title,
        content=payload.content,
        urgency=payload.urgency,
        channels=[c.value for c in payload.channels],
    )
    comm_repo.db.add(announcement)
    await comm_repo.db.flush()
    await comm_repo.db.refresh(announcement)
    return AnnouncementResource.model_validate(announcement)


@router.get(
    "/announcements/houses/{house_id}",
    response_model=list[AnnouncementResource],
    summary="Lister les annonces d'une maison",
    description="Récupère les annonces d'une maison donnée.",
)
async def list_announcements(
    house_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    comm_repo: CommunicationRepository = Depends(get_communication_repository),
) -> list[AnnouncementResource]:
    announcements = await comm_repo.get_announcements_by_house(house_id)
    return [AnnouncementResource.model_validate(a) for a in announcements]


@router.get(
    "/preferences",
    response_model=list[NotificationPreferenceResource],
    summary="Mes préférences de notification",
    description="Liste les préférences de routage des notifications pour l'utilisateur connecté.",
)
async def get_my_preferences(
    current_user: User = Depends(get_current_user),
    comm_repo: CommunicationRepository = Depends(get_communication_repository),
) -> list[NotificationPreferenceResource]:
    prefs = await comm_repo.get_user_preferences(current_user.id)
    return [NotificationPreferenceResource.model_validate(p) for p in prefs]


@router.put(
    "/preferences",
    response_model=NotificationPreferenceResource,
    summary="Mettre à jour une préférence de notification",
    description="Active ou désactive un canal pour un type d'événement donné.",
)
async def update_preference(
    payload: UpdateNotificationPreferenceRequest,
    current_user: User = Depends(get_current_user),
    comm_repo: CommunicationRepository = Depends(get_communication_repository),
) -> NotificationPreferenceResource:
    pref = await comm_repo.set_user_preference(
        current_user.id, payload.event_type, payload.channel, payload.enabled
    )
    return NotificationPreferenceResource.model_validate(pref)
