"""Endpoints API v1 — Salubrité et tours de nettoyage."""
import uuid

from fastapi import APIRouter, Depends, status

from app.api.v1.dependencies import get_cleaning_service, get_current_user
from app.models.user import User
from app.requests.communication import (
    CompleteCleaningTurnRequest,
    CreateCleaningScheduleRequest,
)
from app.resources.communication import (
    CleaningScheduleResource,
    CleaningTurnResource,
)
from app.services.cleaning_service import CleaningService

router = APIRouter()


@router.post(
    "/schedules",
    response_model=CleaningScheduleResource,
    status_code=status.HTTP_201_CREATED,
    summary="Configurer un calendrier de salubrité",
    description="Initialise le calendrier et la rotation équitable des tours de nettoyage pour une maison.",
)
async def create_cleaning_schedule(
    payload: CreateCleaningScheduleRequest,
    current_user: User = Depends(get_current_user),
    service: CleaningService = Depends(get_cleaning_service),
) -> CleaningScheduleResource:
    schedule = await service.create_or_update_schedule(current_user, payload)
    _, turns = await service.get_schedule(schedule.house_id)
    res = CleaningScheduleResource.model_validate(schedule)
    res.turns = [CleaningTurnResource.model_validate(t) for t in turns]
    return res


@router.get(
    "/houses/{house_id}",
    response_model=CleaningScheduleResource | None,
    summary="Consulter le calendrier et les tours d'une maison",
    description="Récupère le calendrier de salubrité et la liste des tours programmés.",
)
async def get_cleaning_schedule(
    house_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    service: CleaningService = Depends(get_cleaning_service),
) -> CleaningScheduleResource | None:
    schedule, turns = await service.get_schedule(house_id)
    if not schedule:
        return None
    res = CleaningScheduleResource.model_validate(schedule)
    res.turns = [CleaningTurnResource.model_validate(t) for t in turns]
    return res


@router.post(
    "/turns/{turn_id}/complete",
    response_model=CleaningTurnResource,
    summary="Valider un tour de salubrité",
    description="Enregistre la réalisation du nettoyage avec photo justificative.",
)
async def complete_cleaning_turn(
    turn_id: uuid.UUID,
    payload: CompleteCleaningTurnRequest,
    current_user: User = Depends(get_current_user),
    service: CleaningService = Depends(get_cleaning_service),
) -> CleaningTurnResource:
    turn = await service.complete_turn(current_user, turn_id, payload)
    return CleaningTurnResource.model_validate(turn)
