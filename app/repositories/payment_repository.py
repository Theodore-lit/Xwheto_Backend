"""Repository — Paiements, portefeuilles, transactions et relances."""
import uuid
from decimal import Decimal
from typing import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.models.enums import PaymentStatus, TxStatus, WalletTxType, WithdrawalStatus
from app.models.payment import Payment, PaymentReminder, Wallet, WalletTransaction, WithdrawalRequest
from app.repositories.base import BaseRepository


class PaymentRepository(BaseRepository[Payment]):
    """Accès données pour les paiements, portefeuilles et relances."""

    def __init__(self, db) -> None:
        super().__init__(Payment, db)

    # -------------------------------------------------------------------------
    # Paiements
    # -------------------------------------------------------------------------
    async def get_by_fedapay_id(self, fedapay_transaction_id: str) -> Payment | None:
        """Récupère un paiement via sa référence Fedapay (idempotence webhook)."""
        stmt = select(Payment).where(Payment.fedapay_transaction_id == fedapay_transaction_id)
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def get_payments_for_lease(self, lease_id: uuid.UUID) -> list[Payment]:
        """Retourne l'historique des paiements pour un bail donné."""
        stmt = (
            select(Payment)
            .where(Payment.lease_id == lease_id)
            .order_by(Payment.created_at.desc())
        )
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def get_successful_payments_count_for_lease(self, lease_id: uuid.UUID) -> int:
        """Compte les paiements réussis pour un bail."""
        stmt = (
            select(func.count())
            .select_from(Payment)
            .where(Payment.lease_id == lease_id, Payment.status == PaymentStatus.REUSSI)
        )
        res = await self.db.execute(stmt)
        return res.scalar_one()

    # -------------------------------------------------------------------------
    # Portefeuille & Transactions
    # -------------------------------------------------------------------------
    async def get_or_create_wallet(self, owner_user_id: uuid.UUID) -> Wallet:
        """Récupère le wallet d'un bailleur ou le crée avec un solde à 0."""
        stmt = (
            select(Wallet)
            .where(Wallet.owner_user_id == owner_user_id)
            .options(selectinload(Wallet.transactions))
        )
        res = await self.db.execute(stmt)
        wallet = res.scalar_one_or_none()
        if not wallet:
            wallet = Wallet(owner_user_id=owner_user_id, balance=Decimal("0"))
            self.db.add(wallet)
            await self.db.flush()
            await self.db.refresh(wallet)
        return wallet

    async def add_wallet_transaction(self, tx: WalletTransaction) -> WalletTransaction:
        """Ajoute une écriture comptable dans le wallet."""
        self.db.add(tx)
        await self.db.flush()
        await self.db.refresh(tx)
        return tx

    async def get_wallet_transactions(self, wallet_id: uuid.UUID) -> list[WalletTransaction]:
        """Retourne les transactions du portefeuille ordonnées chronologiquement."""
        stmt = (
            select(WalletTransaction)
            .where(WalletTransaction.wallet_id == wallet_id)
            .order_by(WalletTransaction.created_at.desc())
        )
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    # -------------------------------------------------------------------------
    # Demandes de retrait
    # -------------------------------------------------------------------------
    async def add_withdrawal_request(self, req: WithdrawalRequest) -> WithdrawalRequest:
        """Enregistre une demande de retrait vers Mobile Money."""
        self.db.add(req)
        await self.db.flush()
        await self.db.refresh(req)
        return req

    async def get_withdrawals_for_wallet(self, wallet_id: uuid.UUID) -> list[WithdrawalRequest]:
        """Liste les demandes de retrait d'un portefeuille."""
        stmt = (
            select(WithdrawalRequest)
            .where(WithdrawalRequest.wallet_id == wallet_id)
            .order_by(WithdrawalRequest.requested_at.desc())
        )
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    # -------------------------------------------------------------------------
    # Relances (Payment Reminders)
    # -------------------------------------------------------------------------
    async def get_reminder(self, lease_id: uuid.UUID, period_label: str, level: int) -> PaymentReminder | None:
        """Vérifie si une relance d'un certain niveau a déjà été envoyée pour cette période."""
        stmt = select(PaymentReminder).where(
            PaymentReminder.lease_id == lease_id,
            PaymentReminder.period_label == period_label,
            PaymentReminder.level == level,
        )
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def add_reminder(self, reminder: PaymentReminder) -> PaymentReminder:
        """Enregistre l'envoi d'une relance."""
        self.db.add(reminder)
        await self.db.flush()
        await self.db.refresh(reminder)
        return reminder
