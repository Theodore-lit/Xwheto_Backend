"""Service — Litiges et recommandations IA (Xwétô-Assist).

La plateforme reste neutre : l'IA propose une recommandation consultative
sans décision contraignante de l'administration.
"""
import uuid
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError
from app.models.communication import AiRecommendation, Dispute, DisputeMessage
from app.models.enums import DisputeStatus
from app.models.user import User
from app.repositories.communication_repository import CommunicationRepository
from app.requests.communication import OpenDisputeRequest, RequestAiRecommendationRequest, SendDisputeMessageRequest


class DisputeService:
    """Gestion des litiges, messagerie bilatérale et avis consultatif IA."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.comm_repo = CommunicationRepository(db)

    async def open_dispute(self, user: User, req: OpenDisputeRequest) -> Dispute:
        """Ouvre un litige formel avec justificatif obligatoire."""
        if user.id == req.against_user_id:
            raise ConflictError("Vous ne pouvez pas ouvrir un litige contre vous-même.")

        dispute = Dispute(
            related_object_type=req.related_object_type,
            related_object_id=req.related_object_id,
            opened_by_user_id=user.id,
            against_user_id=req.against_user_id,
            reason=req.reason,
            evidence_url=req.evidence_url,
            status=DisputeStatus.OUVERTE,
        )
        return await self.comm_repo.add_dispute(dispute)

    async def get_dispute(self, user: User, dispute_id: uuid.UUID) -> Dispute:
        """Consulte les détails et messages d'un litige (parties prenantes uniquement)."""
        dispute = await self.comm_repo.get_dispute_with_messages(dispute_id)
        if not dispute:
            raise NotFoundError("Litige introuvable.")

        if user.id not in (dispute.opened_by_user_id, dispute.against_user_id):
            raise PermissionDeniedError("Vous n'êtes pas partie prenante de ce litige.")

        return dispute

    async def send_message(
        self, user: User, dispute_id: uuid.UUID, req: SendDisputeMessageRequest
    ) -> DisputeMessage:
        """Envoie un message dans le cadre d'un litige ouvert."""
        dispute = await self.get_dispute(user, dispute_id)
        if dispute.status == DisputeStatus.RESOLUE:
            raise ConflictError("Ce litige est déjà résolu, impossible d'envoyer un message.")

        if dispute.status == DisputeStatus.OUVERTE:
            dispute.status = DisputeStatus.EN_DISCUSSION
            await self.db.flush()

        msg = DisputeMessage(
            dispute_id=dispute.id,
            author_id=user.id,
            message=req.message,
            attachment_url=req.attachment_url,
        )
        return await self.comm_repo.add_message(msg)

    async def resolve_dispute(self, user: User, dispute_id: uuid.UUID) -> Dispute:
        """Clôture amiable d'un litige."""
        dispute = await self.get_dispute(user, dispute_id)
        dispute.status = DisputeStatus.RESOLUE
        dispute.resolved_at = datetime.now(timezone.utc)
        await self.db.flush()
        return dispute

    async def generate_ai_recommendation(
        self, user: User, dispute_id: uuid.UUID, req: RequestAiRecommendationRequest
    ) -> AiRecommendation:
        """Génère une recommandation consultative non-contraignante via Xwétô-Assist."""
        dispute = await self.get_dispute(user, dispute_id)

        # Simulation de l'analyse juridique & historique Xwétô
        analysis = (
            f"Analyse consultative Xwétô-Assist : Le litige porte sur l'objet '{dispute.related_object_type.value}'. "
            "Selon les pratiques courantes et les dispositions contractuelles du bail, il est suggéré un accord amiable. "
            "Cette recommandation est strictement indicative et n'engage pas la responsabilité de la plateforme."
        )

        rec = AiRecommendation(
            dispute_id=dispute.id,
            requested_by_user_id=user.id,
            content=analysis,
            based_on={
                "dispute_reason": dispute.reason,
                "evidence_url": dispute.evidence_url,
                "extra_context": req.context_details,
            },
            generated_at=datetime.now(timezone.utc),
        )
        return await self.comm_repo.add_ai_recommendation(rec)
