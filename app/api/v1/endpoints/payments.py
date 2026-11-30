"""Endpoints API v1 — Paiements, retraits, ponctualité, déductions de caution et exports."""
import uuid
from datetime import date

from fastapi import APIRouter, Depends, Header, Request, Response, status

from app.api.v1.dependencies import (
    get_current_user,
    get_export_service,
    get_payment_service,
    get_wallet_service,
)
from app.models.user import User
from app.requests.payments import (
    InitializePaymentRequest,
    ProposeDepositDeductionRequest,
    RecordCashPaymentRequest,
    RequestWithdrawalRequest,
    ReviewDepositDeductionRequest,
)
from app.resources.payment import (
    DepositDeductionResource,
    PaymentResource,
    PunctualityScoreResource,
    WalletResource,
    WalletTransactionResource,
    WithdrawalResource,
)
from app.services.export_service import ExportService
from app.services.payment_service import PaymentService
from app.services.wallet_service import WalletService

router = APIRouter()


# -----------------------------------------------------------------------------
# Paiements
# -----------------------------------------------------------------------------

@router.post(
    "/initialize",
    summary="Initialiser un paiement de loyer Fedapay",
    description="Génère une session de paiement sécurisée en ligne.",
)
async def initialize_payment(
    payload: InitializePaymentRequest,
    current_user: User = Depends(get_current_user),
    service: PaymentService = Depends(get_payment_service),
) -> dict:
    payment, checkout_url = await service.initialize_fedapay_payment(current_user, payload)
    return {
        "payment": PaymentResource.model_validate(payment),
        "checkout_url": checkout_url,
    }


@router.post(
    "/cash",
    response_model=PaymentResource,
    status_code=status.HTTP_201_CREATED,
    summary="Enregistrer un paiement en espèces (Cash)",
    description="Permet au bailleur ou gestionnaire d'enregistrer un règlement physique avec justificatif.",
)
async def record_cash_payment(
    payload: RecordCashPaymentRequest,
    current_user: User = Depends(get_current_user),
    service: PaymentService = Depends(get_payment_service),
) -> PaymentResource:
    payment = await service.record_cash_payment(current_user, payload)
    return PaymentResource.model_validate(payment)


@router.post(
    "/webhook/fedapay",
    status_code=status.HTTP_200_OK,
    summary="Webhook Fedapay",
    description="Notification de confirmation de paiement (vérification stricte de la signature HMAC).",
)
async def fedapay_webhook(
    request: Request,
    x_fedapay_signature: str | None = Header(default=None),
    service: PaymentService = Depends(get_payment_service),
) -> dict:
    body_bytes = await request.body()
    payload = await request.json()
    success = await service.handle_fedapay_webhook(body_bytes, x_fedapay_signature, payload)
    return {"received": True, "processed": success}


# -----------------------------------------------------------------------------
# Portefeuille Bailleur & Retraits
# -----------------------------------------------------------------------------

@router.get(
    "/wallet",
    response_model=WalletResource,
    summary="Consulter mon portefeuille bailleur",
    description="Affiche le solde disponible issu des loyers perçus.",
)
async def get_my_wallet(
    current_user: User = Depends(get_current_user),
    service: WalletService = Depends(get_wallet_service),
) -> WalletResource:
    wallet = await service.get_wallet(current_user)
    return WalletResource.model_validate(wallet)


@router.get(
    "/wallet/transactions",
    response_model=list[WalletTransactionResource],
    summary="Historique des transactions du portefeuille",
)
async def get_wallet_transactions(
    current_user: User = Depends(get_current_user),
    service: WalletService = Depends(get_wallet_service),
) -> list[WalletTransactionResource]:
    txs = await service.get_transactions(current_user)
    return [WalletTransactionResource.model_validate(t) for t in txs]


@router.post(
    "/wallet/withdraw",
    response_model=WithdrawalResource,
    status_code=status.HTTP_201_CREATED,
    summary="Demander un retrait vers Mobile Money",
    description="Débite le solde disponible et initie le virement vers le numéro Mobile Money spécifié.",
)
async def request_withdrawal(
    payload: RequestWithdrawalRequest,
    current_user: User = Depends(get_current_user),
    service: WalletService = Depends(get_wallet_service),
) -> WithdrawalResource:
    req = await service.request_withdrawal(current_user, payload.amount, payload.destination)
    return WithdrawalResource.model_validate(req)


# -----------------------------------------------------------------------------
# Score de Ponctualité & Caution (Modules I / L)
# -----------------------------------------------------------------------------

@router.get(
    "/punctuality/{lease_id}",
    response_model=PunctualityScoreResource,
    summary="Score de ponctualité locataire",
    description="Calcul en temps réel du taux de respect des dates d'échéance de paiement de loyer.",
)
async def get_punctuality_score(
    lease_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    service: PaymentService = Depends(get_payment_service),
) -> PunctualityScoreResource:
    return await service.calculate_punctuality_score(current_user, lease_id)


@router.post(
    "/deposit-deductions",
    response_model=DepositDeductionResource,
    status_code=status.HTTP_201_CREATED,
    summary="Proposer une déduction sur caution",
    description="Bailleur proposant une retenue sur caution avec justificatif obligatoire.",
)
async def propose_deposit_deduction(
    payload: ProposeDepositDeductionRequest,
    current_user: User = Depends(get_current_user),
    service: PaymentService = Depends(get_payment_service),
) -> DepositDeductionResource:
    deduction = await service.propose_deposit_deduction(current_user, payload)
    return DepositDeductionResource.model_validate(deduction)


@router.post(
    "/deposit-deductions/{deduction_id}/review",
    response_model=DepositDeductionResource,
    summary="Valider ou contester une déduction sur caution",
    description="Action réservée au locataire du bail.",
)
async def review_deposit_deduction(
    deduction_id: uuid.UUID,
    payload: ReviewDepositDeductionRequest,
    current_user: User = Depends(get_current_user),
    service: PaymentService = Depends(get_payment_service),
) -> DepositDeductionResource:
    deduction = await service.review_deposit_deduction(current_user, deduction_id, payload)
    return DepositDeductionResource.model_validate(deduction)


# -----------------------------------------------------------------------------
# Exports filtrables
# -----------------------------------------------------------------------------

@router.get(
    "/export/csv",
    summary="Exporter l'historique des paiements",
    description="Génération CSV filtrable par période et maison.",
)
async def export_payments(
    house_id: uuid.UUID | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    current_user: User = Depends(get_current_user),
    service: ExportService = Depends(get_export_service),
) -> Response:
    csv_data = await service.export_payments_csv(house_id, start_date, end_date)
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=paiements_xweto.csv"},
    )
