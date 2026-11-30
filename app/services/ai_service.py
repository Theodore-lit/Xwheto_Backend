"""Service — Assistant IA Xwétô-Assist (Module H).

Fournit des réponses contextuelles et situationnelles (compte, loyers, baux)
ainsi que des conseils d'utilisation de l'application Xwétô.
"""
import uuid
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.communication import AiConversation
from app.models.enums import LeaseStatus, PaymentStatus
from app.models.user import User
from app.repositories.ai_repository import AiRepository
from app.repositories.house_repository import HouseRepository
from app.repositories.lease_repository import LeaseRepository
from app.repositories.payment_repository import PaymentRepository
from app.requests.payments import AskAiRequest


class AiService:
    """Service d'intelligence artificielle Xwétô-Assist."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.ai_repo = AiRepository(db)
        self.lease_repo = LeaseRepository(db)
        self.pay_repo = PaymentRepository(db)
        self.house_repo = HouseRepository(db)

    async def ask(self, user: User, req: AskAiRequest) -> AiConversation:
        """Traite une requête utilisateur et génère une réponse assistée par le contexte Xwétô."""
        user_msg = req.message.lower()
        context_type = req.context_type

        # 1. Analyse situationnelle (synthèse des contrats / loyers de l'utilisateur)
        if context_type == "situation" or "loyer" in user_msg or "bail" in user_msg or "compte" in user_msg:
            leases = await self.lease_repo.get_leases_for_tenant(user.id)
            active_leases = [l for l in leases if l.status == LeaseStatus.ACTIF]

            if not active_leases:
                houses = await self.house_repo.get_houses_by_owner(user.id)
                if houses:
                    response_text = (
                        f"Bonjour {user.full_name}, vous êtes enregistré comme bailleur sur {len(houses)} maison(s). "
                        "Vos unités sont prêtes à accueillir des baux ou des relevés d'index."
                    )
                else:
                    response_text = (
                        f"Bonjour {user.full_name}, aucun bail actif n'est rattaché à votre compte pour le moment. "
                        "Vous pouvez accepter une invitation de votre bailleur ou ajouter un bien."
                    )
            else:
                lease = active_leases[0]
                payments = await self.pay_repo.get_payments_for_lease(lease.id)
                recent_paid = any(p.status == PaymentStatus.REUSSI for p in payments)
                status_str = "à jour" if recent_paid else "en attente de règlement"
                response_text = (
                    f"Situation de votre compte : Vous avez un bail actif avec un loyer mensuel de {lease.rent_amount} FCFA. "
                    f"Votre statut de paiement est actuellement {status_str}."
                )

        # 2. Aide sur l'usage de l'application
        elif "compteur" in user_msg or "ocr" in user_msg or "index" in user_msg:
            response_text = (
                "Pour relever un compteur : rendez-vous dans la section 'Relevés d'index', prenez en photo le compteur "
                "(électricité ou eau) et saisissez la valeur. La partie adverse recevra une notification pour valider croisée le relevé."
            )
        elif "caution" in user_msg or "avance" in user_msg:
            response_text = (
                "Les avances et cautions sont sécurisées et consignées dans votre contrat dès la signature. "
                "Toute déduction éventuelle lors de la sortie exige un justificatif obligatoire et peut être contestée."
            )
        else:
            response_text = (
                f"Xwétô-Assist : Je suis là pour vous accompagner dans la gestion transparente de vos locations, "
                "vos paiements de loyer, le suivi des compteurs et les litiges éventuels. Comment puis-je vous aider ?"
            )

        conv = AiConversation(
            user_id=user.id,
            message=req.message,
            response=response_text,
            context_type=context_type,
        )
        return await self.ai_repo.add_conversation(conv)

    async def get_history(self, user: User) -> list[AiConversation]:
        """Historique des échanges."""
        return await self.ai_repo.get_user_conversations(user.id)
