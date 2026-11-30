"""Endpoints API v1 — Documents légaux et Paramètres de site (Publics et Admin)."""
from fastapi import APIRouter, Depends, status

from app.api.v1.dependencies import (
    get_legal_content_service,
    get_site_settings_service,
    require_admin_user,
)
from app.models.enums import LegalDocType
from app.models.user import User
from app.requests.admin import CreateLegalDocumentRequest, UpdateSiteSettingRequest
from app.resources.admin import LegalDocumentResource, SiteSettingResource
from app.services.legal_content_service import LegalContentService, SiteSettingsService

router = APIRouter()


# -----------------------------------------------------------------------------
# Endpoints PUBLICS (Lecture seule, sans authentification requise)
# -----------------------------------------------------------------------------

@router.get(
    "/legal/{doc_type}",
    response_model=LegalDocumentResource,
    summary="Consulter la dernière version d'un document légal (Public)",
    description="Accessible sans token pour afficher les CGU ou la politique de confidentialité sur le web/mobile.",
)
async def get_public_legal_document(
    doc_type: LegalDocType,
    service: LegalContentService = Depends(get_legal_content_service),
) -> LegalDocumentResource:
    doc = await service.get_latest_document(doc_type)
    return LegalDocumentResource.model_validate(doc)


@router.get(
    "/site-settings",
    summary="Consulter les paramètres publics du site (Public)",
    description="Accessible sans token pour récupérer les configurations du site et de la landing page.",
)
async def get_public_site_settings(
    service: SiteSettingsService = Depends(get_site_settings_service),
) -> dict:
    return await service.get_all_settings()


# -----------------------------------------------------------------------------
# Endpoints ADMIN (Protégés par admin_roles)
# -----------------------------------------------------------------------------

@router.post(
    "/admin/legal",
    response_model=LegalDocumentResource,
    status_code=status.HTTP_201_CREATED,
    summary="Créer / Publier une nouvelle version de document légal (Admin)",
    description="Incrémente automatiquement le numéro de version (CGU / Politique).",
)
async def create_legal_document(
    payload: CreateLegalDocumentRequest,
    admin_user: User = Depends(require_admin_user),
    service: LegalContentService = Depends(get_legal_content_service),
) -> LegalDocumentResource:
    doc = await service.create_new_version(admin_user, payload)
    return LegalDocumentResource.model_validate(doc)


@router.put(
    "/admin/site-settings",
    response_model=SiteSettingResource,
    summary="Mettre à jour un paramètre global du site (Super Admin)",
    description="Enregistre ou modifie une clé de configuration globale.",
)
async def update_site_setting(
    payload: UpdateSiteSettingRequest,
    admin_user: User = Depends(require_admin_user),
    service: SiteSettingsService = Depends(get_site_settings_service),
) -> SiteSettingResource:
    setting = await service.update_setting(admin_user, payload)
    return SiteSettingResource.model_validate(setting)
