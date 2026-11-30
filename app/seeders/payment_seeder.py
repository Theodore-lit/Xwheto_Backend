"""Seeder pour les paiements et portefeuilles."""
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import PaymentMethod, PaymentStatus, TxStatus, WalletTxType
from app.models.payment import Payment, Wallet, WalletTransaction
from app.seeders.base_seeder import BaseSeeder


class PaymentSeeder(BaseSeeder):
    """Seeder pour les paiements."""

    async def seed(self) -> None:
        """Crée les portefeuilles et paiements."""
        # Vérifier si les portefeuilles existent
        existing = await self.session.execute(select(Wallet))
        if existing.scalars().first():
            print("[SKIP]  Les portefeuilles existent déjà, seeding skippé")
            return

        now = datetime.now(timezone.utc)

        # Créer les portefeuilles des bailleurs
        wallets = [
            Wallet(
                id=uuid.UUID("70000000-0000-0000-0000-000000000001"),
                owner_user_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),  # Alice
                balance=Decimal("550000"),
                currency="XOF",
                updated_at=now,
            ),
            Wallet(
                id=uuid.UUID("70000000-0000-0000-0000-000000000002"),
                owner_user_id=uuid.UUID("00000000-0000-0000-0000-000000000005"),  # Eric
                balance=Decimal("600000"),
                currency="XOF",
                updated_at=now,
            ),
        ]

        for wallet in wallets:
            self.session.add(wallet)

        # Créer des paiements
        payments = [
            # Paiement de Bob pour le mois en cours
            Payment(
                id=uuid.UUID("80000000-0000-0000-0000-000000000001"),
                lease_id=uuid.UUID("50000000-0000-0000-0000-000000000001"),
                payer_user_id=uuid.UUID("00000000-0000-0000-0000-000000000002"),
                recorded_by_user_id=None,
                amount=Decimal("55000"),
                payment_method=PaymentMethod.FEDAPAY,
                status=PaymentStatus.REUSSI,
                fedapay_transaction_id="FEDAPAY_TX_001",
                receipt_pdf_url="https://via.placeholder.com/pdf?text=Receipt+1",
                paid_at=now - timedelta(days=5),
            ),
            # Paiement antérieur de Bob
            Payment(
                id=uuid.UUID("80000000-0000-0000-0000-000000000002"),
                lease_id=uuid.UUID("50000000-0000-0000-0000-000000000001"),
                payer_user_id=uuid.UUID("00000000-0000-0000-0000-000000000002"),
                recorded_by_user_id=None,
                amount=Decimal("55000"),
                payment_method=PaymentMethod.FEDAPAY,
                status=PaymentStatus.REUSSI,
                fedapay_transaction_id="FEDAPAY_TX_002",
                receipt_pdf_url="https://via.placeholder.com/pdf?text=Receipt+2",
                paid_at=now - timedelta(days=35),
            ),
            # Paiement de Diana
            Payment(
                id=uuid.UUID("80000000-0000-0000-0000-000000000003"),
                lease_id=uuid.UUID("50000000-0000-0000-0000-000000000002"),
                payer_user_id=uuid.UUID("00000000-0000-0000-0000-000000000004"),
                recorded_by_user_id=None,
                amount=Decimal("60000"),
                payment_method=PaymentMethod.FEDAPAY,
                status=PaymentStatus.REUSSI,
                fedapay_transaction_id="FEDAPAY_TX_003",
                receipt_pdf_url="https://via.placeholder.com/pdf?text=Receipt+3",
                paid_at=now - timedelta(days=3),
            ),
            # Paiement antérieur de Diana
            Payment(
                id=uuid.UUID("80000000-0000-0000-0000-000000000004"),
                lease_id=uuid.UUID("50000000-0000-0000-0000-000000000002"),
                payer_user_id=uuid.UUID("00000000-0000-0000-0000-000000000004"),
                recorded_by_user_id=None,
                amount=Decimal("60000"),
                payment_method=PaymentMethod.FEDAPAY,
                status=PaymentStatus.REUSSI,
                fedapay_transaction_id="FEDAPAY_TX_004",
                receipt_pdf_url="https://via.placeholder.com/pdf?text=Receipt+4",
                paid_at=now - timedelta(days=33),
            ),
        ]

        for payment in payments:
            self.session.add(payment)

        # Créer les transactions de portefeuille
        transactions = [
            # Transactions pour Alice (2 paiements reçus = 110000)
            WalletTransaction(
                id=uuid.UUID("90000000-0000-0000-0000-000000000001"),
                wallet_id=uuid.UUID("70000000-0000-0000-0000-000000000001"),
                type=WalletTxType.CREDIT,
                amount=Decimal("55000"),
                related_payment_id=uuid.UUID("80000000-0000-0000-0000-000000000001"),
                status=TxStatus.REUSSI,
            ),
            WalletTransaction(
                id=uuid.UUID("90000000-0000-0000-0000-000000000002"),
                wallet_id=uuid.UUID("70000000-0000-0000-0000-000000000001"),
                type=WalletTxType.CREDIT,
                amount=Decimal("55000"),
                related_payment_id=uuid.UUID("80000000-0000-0000-0000-000000000002"),
                status=TxStatus.REUSSI,
            ),
            WalletTransaction(
                id=uuid.UUID("90000000-0000-0000-0000-000000000003"),
                wallet_id=uuid.UUID("70000000-0000-0000-0000-000000000001"),
                type=WalletTxType.DEBIT,
                amount=Decimal("60000"),
                related_payment_id=None,
                status=TxStatus.REUSSI,
            ),
            # Transactions pour Eric (2 paiements reçus = 120000)
            WalletTransaction(
                id=uuid.UUID("90000000-0000-0000-0000-000000000004"),
                wallet_id=uuid.UUID("70000000-0000-0000-0000-000000000002"),
                type=WalletTxType.CREDIT,
                amount=Decimal("60000"),
                related_payment_id=uuid.UUID("80000000-0000-0000-0000-000000000003"),
                status=TxStatus.REUSSI,
            ),
            WalletTransaction(
                id=uuid.UUID("90000000-0000-0000-0000-000000000005"),
                wallet_id=uuid.UUID("70000000-0000-0000-0000-000000000002"),
                type=WalletTxType.CREDIT,
                amount=Decimal("60000"),
                related_payment_id=uuid.UUID("80000000-0000-0000-0000-000000000004"),
                status=TxStatus.REUSSI,
            ),
        ]

        for tx in transactions:
            self.session.add(tx)

        await self.commit()
        print(f"[OK] {len(wallets)} portefeuilles, {len(payments)} paiements et {len(transactions)} transactions créés")
