"""Service — Paiements de loyers (Fedapay, cash, webhooks sécurisés)."""
import asyncio
import hashlib
import hmac
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError
from app.models.enums import DeductionStatus, PaymentMethod, PaymentStatus
from app.models.house import House, Unit
from app.models.lease import DepositDeduction, Lease
from app.models.payment import Payment
from app.models.user import User
from app.policies.lease_policy import LeasePolicy
from app.repositories.house_repository import HouseRepository
from app.repositories.lease_repository import LeaseRepository
from app.repositories.payment_repository import PaymentRepository
from app.requests.payments import (
    InitializePaymentRequest,
    ProposeDepositDeductionRequest,
    RecordCashPaymentRequest,
    ReviewDepositDeductionRequest,
)
from app.resources.payment import PunctualityScoreResource
from app.services.wallet_service import WalletService
from app.tasks.payment_tasks import generate_receipt_task


class PaymentService:
    """Orchestration des paiements de loyer et opérations financières."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.pay_repo = PaymentRepository(db)
        self.lease_repo = LeaseRepository(db)
        self.house_repo = HouseRepository(db)
        self.wallet_service = WalletService(db)

    # -------------------------------------------------------------------------
    # Initialisation de paiement Fedapay
    # -------------------------------------------------------------------------
    async def initialize_fedapay_payment(self, user: User, req: InitializePaymentRequest) -> tuple[Payment, str]:
        """Crée un paiement en attente et génère l'URL de paiement Fedapay."""
        lease = await self.lease_repo.get_by_id(req.lease_id)
        if not lease:
            raise NotFoundError("Bail introuvable.")

        LeasePolicy.require_party_of_lease(user, lease.tenant_user_id, lease.unit_id)

        # Création de l'enregistrement de paiement initial
        payment = Payment(
            lease_id=lease.id,
            payer_user_id=user.id,
            amount=req.amount,
            payment_method=PaymentMethod.FEDAPAY,
            status=PaymentStatus.EN_ATTENTE,
        )
        await self.pay_repo.add(payment)

        # Simulation / construction de l'URL de redirection Fedapay
        checkout_url = f"https://checkout.fedapay.com/pay/{payment.id}"
        return payment, checkout_url

    # -------------------------------------------------------------------------
    # Traitement Webhook Fedapay sécurisé
    # -------------------------------------------------------------------------
    async def handle_fedapay_webhook(self, raw_body: bytes, signature_header: str | None, payload: dict[str, Any]) -> bool:
        """Vérifie la signature HMAC du webhook et confirme le paiement."""
        # 1. Vérification de la signature HMAC-SHA256
        if settings.FEDAPAY_API_KEY:
            expected_sig = hmac.new(
                settings.FEDAPAY_API_KEY.encode(), raw_body, hashlib.sha256
            ).hexdigest()
            if not signature_header or not hmac.compare_digest(signature_header, expected_sig):
                raise PermissionDeniedError("Signature de webhook Fedapay invalide.")

        # 2. Extraction des données
        event_entity = payload.get("entity", {})
        tx_id = str(event_entity.get("id"))
        status = payload.get("event") or event_entity.get("status")

        # Idempotence : vérifier si la transaction a déjà été traitée
        existing = await self.pay_repo.get_by_fedapay_id(tx_id)
        if existing and existing.status == PaymentStatus.REUSSI:
            return True

        # Récupération du paiement via métadonnées ou id passé
        custom_metadata = event_entity.get("custom_metadata", {})
        payment_id_str = custom_metadata.get("payment_id") or payload.get("payment_id")
        payment = None
        if payment_id_str:
            payment = await self.pay_repo.get_by_id(uuid.UUID(payment_id_str))

        if not payment and existing:
            payment = existing

        if not payment:
            return False

        if status in ("transaction.approved", "approved"):
            payment.status = PaymentStatus.REUSSI
            payment.fedapay_transaction_id = tx_id
            payment.paid_at = datetime.now(timezone.utc)
            await self.db.flush()

            # Crédit du portefeuille du bailleur
            lease = await self.lease_repo.get_by_id(payment.lease_id)
            if lease:
                unit = await self.house_repo.get_unit_with_house(lease.unit_id)
                if unit:
                    await self.wallet_service.credit_wallet_for_payment(
                        owner_user_id=unit.house.owner_user_id,
                        payment_id=payment.id,
                        amount=payment.amount,
                    )

            # Déclenchement de la génération de quittance / reçu PDF en tâche de fond
            asyncio.create_task(generate_receipt_task(payment.id, self.db))

        elif status in ("transaction.canceled", "canceled", "declined"):
            payment.status = PaymentStatus.ECHOUE
            await self.db.flush()

        return True

    # -------------------------------------------------------------------------
    # Enregistrement paiement Cash (Espèces)
    # -------------------------------------------------------------------------
    async def record_cash_payment(self, user: User, req: RecordCashPaymentRequest) -> Payment:
        """Enregistre un paiement en espèces validé par le bailleur / gestionnaire."""
        lease = await self.lease_repo.get_by_id(req.lease_id)
        if not lease:
            raise NotFoundError("Bail introuvable.")

        # Vérifie que le gestionnaire/bailleur est bien propriétaire de l'unité
        LeasePolicy.require_bailleur_on_unit(user, lease.unit_id)

        payment = Payment(
            lease_id=lease.id,
            payer_user_id=req.payer_user_id,
            recorded_by_user_id=user.id,
            amount=req.amount,
            payment_method=PaymentMethod.CASH,
            status=PaymentStatus.REUSSI,
            proof_photo_url=req.proof_photo_url,
            paid_at=datetime.now(timezone.utc),
        )
        await self.pay_repo.add(payment)

        # Déclenchement de la génération du reçu PDF
        asyncio.create_task(generate_receipt_task(payment.id, self.db))
        return payment

    # -------------------------------------------------------------------------
    # Score de ponctualité (Module I / L)
    # -------------------------------------------------------------------------
    async def calculate_punctuality_score(self, user: User, lease_id: uuid.UUID) -> PunctualityScoreResource:
        """Calcule le score de ponctualité locataire (0 à 100)."""
        lease = await self.lease_repo.get_by_id(lease_id)
        if not lease:
            raise NotFoundError("Bail introuvable.")

        LeasePolicy.require_party_of_lease(user, lease.tenant_user_id, lease.unit_id)

        payments = await self.pay_repo.get_payments_for_lease(lease_id)
        successful_payments = [p for p in payments if p.status == PaymentStatus.REUSSI and p.paid_at]

        if not successful_payments:
            return PunctualityScoreResource(
                lease_id=lease.id,
                tenant_user_id=lease.tenant_user_id,
                score=100,
                level="Excellent (Nouveau bail)",
                total_payments=0,
                on_time_payments=0,
            )

        # Considéré à l'heure si payé avant ou le 10 du mois
        on_time = [p for p in successful_payments if p.paid_at.day <= 10]
        score = int((len(on_time) / len(successful_payments)) * 100)

        if score >= 90:
            level = "Excellent"
        elif score >= 75:
            level = "Bon"
        elif score >= 50:
            level = "Moyen"
        else:
            level = "Irrégulier / En retard"

        return PunctualityScoreResource(
            lease_id=lease.id,
            tenant_user_id=lease.tenant_user_id,
            score=score,
            level=level,
            total_payments=len(successful_payments),
            on_time_payments=len(on_time),
        )

    # -------------------------------------------------------------------------
    # Gestion des déductions de caution (Module L)
    # -------------------------------------------------------------------------
    async def propose_deposit_deduction(self, user: User, req: ProposeDepositDeductionRequest) -> DepositDeduction:
        """Propose une déduction sur caution avec justificatif obligatoire."""
        lease = await self.lease_repo.get_by_id(req.lease_id)
        if not lease:
            raise NotFoundError("Bail introuvable.")

        LeasePolicy.require_bailleur_on_unit(user, lease.unit_id)

        deduction = DepositDeduction(
            lease_id=lease.id,
            created_by_user_id=user.id,
            label=req.label,
            amount=req.amount,
            evidence_url=req.evidence_url,
            status=DeductionStatus.PROPOSEE,
        )
        self.db.add(deduction)
        await self.db.flush()
        await self.db.refresh(deduction)
        return deduction

    async def review_deposit_deduction(
        self, user: User, deduction_id: uuid.UUID, req: ReviewDepositDeductionRequest
    ) -> DepositDeduction:
        """Validation ou contestation de la déduction par le locataire."""
        deduction = await self.db.get(DepositDeduction, deduction_id)
        if not deduction:
            raise NotFoundError("Déduction introuvable.")

        lease = await self.lease_repo.get_by_id(deduction.lease_id)
        if not lease or lease.tenant_user_id != user.id:
            raise PermissionDeniedError("Seul le locataire du bail peut statuer sur cette déduction.")

        if req.action == "valider":
            deduction.status = DeductionStatus.VALIDEE
        else:
            deduction.status = DeductionStatus.CONTESTEE

        await self.db.flush()
        await self.db.refresh(deduction)
        return deduction
