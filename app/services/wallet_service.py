"""Service — Portefeuille électronique bailleur (balance et retraits)."""
import uuid
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError
from app.models.enums import TxStatus, WalletTxType, WithdrawalStatus
from app.models.payment import Wallet, WalletTransaction, WithdrawalRequest
from app.models.user import User
from app.repositories.payment_repository import PaymentRepository


class WalletService:
    """Gestion du solde bailleur, des mouvements comptables et des retraits."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.pay_repo = PaymentRepository(db)

    async def get_wallet(self, user: User) -> Wallet:
        """Récupère le portefeuille du bailleur connecté."""
        return await self.pay_repo.get_or_create_wallet(user.id)

    async def credit_wallet_for_payment(self, owner_user_id: uuid.UUID, payment_id: uuid.UUID, amount: Decimal) -> None:
        """Crédite le portefeuille du bailleur suite à un paiement réussi."""
        wallet = await self.pay_repo.get_or_create_wallet(owner_user_id)
        wallet.balance += amount

        tx = WalletTransaction(
            wallet_id=wallet.id,
            type=WalletTxType.CREDIT,
            amount=amount,
            related_payment_id=payment_id,
            status=TxStatus.REUSSI,
        )
        await self.pay_repo.add_wallet_transaction(tx)
        await self.db.flush()

    async def request_withdrawal(self, user: User, amount: Decimal, destination: str) -> WithdrawalRequest:
        """Demande de retrait du solde disponible (réservé au propriétaire US16.5)."""
        wallet = await self.pay_repo.get_or_create_wallet(user.id)
        if wallet.balance < amount:
            raise ConflictError("Solde insuffisant pour effectuer ce retrait.")

        # Débit immédiat du solde
        wallet.balance -= amount

        # Écriture transaction
        tx = WalletTransaction(
            wallet_id=wallet.id,
            type=WalletTxType.RETRAIT,
            amount=amount,
            status=TxStatus.EN_ATTENTE,
        )
        await self.pay_repo.add_wallet_transaction(tx)

        # Demande de retrait
        req = WithdrawalRequest(
            wallet_id=wallet.id,
            requested_by_user_id=user.id,
            amount=amount,
            destination=destination,
            status=WithdrawalStatus.EN_ATTENTE,
            requested_at=datetime.now(timezone.utc),
        )
        await self.pay_repo.add_withdrawal_request(req)
        await self.db.flush()
        return req

    async def get_transactions(self, user: User) -> list[WalletTransaction]:
        """Historique des transactions du portefeuille."""
        wallet = await self.pay_repo.get_or_create_wallet(user.id)
        return await self.pay_repo.get_wallet_transactions(wallet.id)
