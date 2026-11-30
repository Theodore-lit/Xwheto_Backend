"""Service de génération PDF (reçus, quittances)."""
import os
import uuid
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from app.utils.pdf_generator import generate_receipt_pdf


class PdfService:
    """Service de génération et de persistance des fichiers PDF."""

    def __init__(self) -> None:
        # Dossier de stockage des PDFs statiques générés
        self.storage_dir = Path("storage/receipts")
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def create_payment_receipt(
        self,
        payment_id: uuid.UUID,
        tenant_name: str,
        owner_name: str,
        unit_label: str,
        house_name: str,
        amount: Decimal,
        payment_method: str,
        paid_at: datetime,
    ) -> str:
        """Génère le PDF du reçu de paiement et retourne son chemin d'accès public/relatif."""
        receipt_num = f"REC-{str(payment_id)[:8].upper()}"
        pdf_bytes = generate_receipt_pdf(
            receipt_number=receipt_num,
            tenant_name=tenant_name,
            owner_name=owner_name,
            unit_label=unit_label,
            house_name=house_name,
            amount=amount,
            payment_method=payment_method,
            paid_at=paid_at,
        )

        file_name = f"{receipt_num}.pdf"
        file_path = self.storage_dir / file_name
        with open(file_path, "wb") as f:
            f.write(pdf_bytes)

        return f"/storage/receipts/{file_name}"
