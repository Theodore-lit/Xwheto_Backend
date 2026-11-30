"""Endpoints API v1 — Maisons."""
import uuid

from fastapi import APIRouter, Depends, status

from app.api.v1.dependencies import get_current_user, get_house_service
from app.models.user import User
from app.requests.houses import (
    CreateHouseRequest,
    CreateUnitRequest,
    UpdateHouseRequest,
)
from app.resources.house import (
    HouseResource,
    HouseWithUnitsResource,
    UnitResource,
)
from app.services.house_service import HouseService

router = APIRouter()


@router.post(
    "",
    response_model=HouseResource,
    status_code=status.HTTP_201_CREATED,
    summary="Créer une maison",
    description="Crée une nouvelle maison et affecte automatiquement le rôle contextuel BAILLEUR à l'utilisateur.",
)
async def create_house(
    payload: CreateHouseRequest,
    current_user: User = Depends(get_current_user),
    house_service: HouseService = Depends(get_house_service),
) -> HouseResource:
    house = await house_service.create_house(current_user, payload)
    return HouseResource.model_validate(house)


@router.get(
    "",
    response_model=list[HouseResource],
    summary="Lister mes maisons",
    description="Retourne les maisons de l'utilisateur (en tant que bailleur ou locataire actif).",
)
async def list_my_houses(
    current_user: User = Depends(get_current_user),
    house_service: HouseService = Depends(get_house_service),
) -> list[HouseResource]:
    houses = await house_service.get_my_houses(current_user)
    return [HouseResource.model_validate(h) for h in houses]


@router.get(
    "/{house_id}",
    response_model=HouseWithUnitsResource,
    summary="Détails d'une maison",
    description="Récupère les informations complètes d'une maison ainsi que ses unités associées.",
)
async def get_house_details(
    house_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    house_service: HouseService = Depends(get_house_service),
) -> HouseWithUnitsResource:
    house = await house_service.get_house_with_units(current_user, house_id)
    return HouseWithUnitsResource.model_validate(house)


@router.put(
    "/{house_id}",
    response_model=HouseResource,
    summary="Mettre à jour une maison",
    description="Met à jour les informations d'une maison (réservé au propriétaire).",
)
async def update_house(
    house_id: uuid.UUID,
    payload: UpdateHouseRequest,
    current_user: User = Depends(get_current_user),
    house_service: HouseService = Depends(get_house_service),
) -> HouseResource:
    house = await house_service.update_house(current_user, house_id, payload)
    return HouseResource.model_validate(house)


@router.post(
    "/{house_id}/units",
    response_model=UnitResource,
    status_code=status.HTTP_201_CREATED,
    summary="Créer une unité dans une maison",
    description="Ajoute une nouvelle unité (chambre, boutique, espace) dans la maison.",
)
async def create_unit(
    house_id: uuid.UUID,
    payload: CreateUnitRequest,
    current_user: User = Depends(get_current_user),
    house_service: HouseService = Depends(get_house_service),
) -> UnitResource:
    unit = await house_service.create_unit(current_user, house_id, payload)
    return UnitResource.model_validate(unit)


@router.get(
    "/{house_id}/units",
    response_model=list[UnitResource],
    summary="Lister les unités d'une maison",
    description="Récupère la liste de toutes les unités d'une maison.",
)
async def list_units_for_house(
    house_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    house_service: HouseService = Depends(get_house_service),
) -> list[UnitResource]:
    units = await house_service.get_units_for_house(current_user, house_id)
    return [UnitResource.model_validate(u) for u in units]
