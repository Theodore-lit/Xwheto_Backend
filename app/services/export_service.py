"""Service d'exportation (rapports financiers et quittances en format CSV/Excel et récapitulatifs)."""
import csv
import io
import uuid
from datetime import date
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import PaymentStatus
from app.models.house import House, Unit
from app.models.lease import Lease
from app.models.payment import Payment


class ExportService:
    """Service d'export de données filtrable par période et maison."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def export_payments_csv(
        self,
        house_id: uuid.UUID | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> str:
        """Génère un export CSV des paiements filtré par période et maison."""
        stmt = (
            select(Payment, Lease, Unit, House)
            .join(Lease, Payment.lease_id == Lease.id)
            .join(Unit, Lease.unit_id == Unit.id)
            .join(House, Unit.house_id == House.id)
            .where(Payment.status == PaymentStatus.REUSSI)
        )

        if house_id:
            stmt = stmt.where(House.id == house_id)
        if start_date:
            stmt = stmt.where(Payment.paid_at >= start_date)
        if end_date:
            stmt = stmt.where(Payment.paid_at <= end_date)

        stmt = stmt.order_by(Payment.paid_at.desc())
        res = await self.db.execute(stmt)
        records = res.all()

        output = io.StringIO()
        writer = csv.writer(output, delimiter=";", quoting=csv.QUOTE_MINIMAL)
        # Entêtes
        writer.writerow(["ID_Paiement", "Maison", "Unite", "Montant_FCFA", "Methode", "Date_Paiement", "Reference"])

        for payment, lease, unit, house in records:
            paid_str = payment.paid_at.strftime("%Y-%m-%d %H:%M:%S") if payment.paid_at else ""
            writer.writerow([
                str(payment.id),
                house.name,
                unit.label,
                str(payment.amount),
                payment.payment_method.value,
                paid_str,
                payment.fedapay_transaction_id or "N/A",
            ])

        return output.getvalue()
