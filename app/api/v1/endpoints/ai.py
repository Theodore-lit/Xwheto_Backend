"""Endpoints API v1 — Assistant IA Xwétô-Assist (Module H)."""
from fastapi import APIRouter, Depends, status

from app.api.v1.dependencies import get_ai_service, get_current_user
from app.models.user import User
from app.requests.payments import AskAiRequest
from app.resources.payment import AiConversationResource
from app.services.ai_service import AiService

router = APIRouter()


@router.post(
    "/ask",
    response_model=AiConversationResource,
    status_code=status.HTTP_201_CREATED,
    summary="Interroger Xwétô-Assist",
    description="Pose une question à l'assistant sur la situation du compte, le loyer ou l'usage de l'application.",
)
async def ask_ai(
    payload: AskAiRequest,
    current_user: User = Depends(get_current_user),
    service: AiService = Depends(get_ai_service),
) -> AiConversationResource:
    conversation = await service.ask(current_user, payload)
    return AiConversationResource.model_validate(conversation)


@router.get(
    "/history",
    response_model=list[AiConversationResource],
    summary="Historique des conversations IA",
    description="Récupère les précédents échanges entre l'utilisateur et Xwétô-Assist.",
)
async def get_history(
    current_user: User = Depends(get_current_user),
    service: AiService = Depends(get_ai_service),
) -> list[AiConversationResource]:
    conversations = await service.get_history(current_user)
    return [AiConversationResource.model_validate(c) for c in conversations]
