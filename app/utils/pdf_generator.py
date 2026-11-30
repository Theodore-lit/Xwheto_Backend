"""Générateur de documents PDF légers et standardisés pour reçus et quittances."""
import io
import uuid
from datetime import datetime
from decimal import Decimal


def generate_receipt_pdf(
    receipt_number: str,
    tenant_name: str,
    owner_name: str,
    unit_label: str,
    house_name: str,
    amount: Decimal,
    payment_method: str,
    paid_at: datetime,
) -> bytes:
    """Génère un reçu de paiement PDF officiel standard Xwétô (format PostScript/PDF minimal)."""
    # Génération d'un PDF textuel conforme ISO 32000-1 minimal
    paid_date_str = paid_at.strftime("%d/%m/%Y à %H:%M")
    
    content = f"""%PDF-1.4
1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj
2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj
3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >> endobj
4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >> endobj
5 0 obj << /Length 450 >>
stream
BT
/F1 20 Tf
50 720 Td
(RECU DE PAIEMENT - XWETO) Tj
/F1 12 Tf
0 -40 Td
(Numero de recu : {receipt_number}) Tj
0 -25 Td
(Date et heure  : {paid_date_str}) Tj
0 -30 Td
(Bailleur        : {owner_name}) Tj
0 -20 Td
(Locataire       : {tenant_name}) Tj
0 -20 Td
(Bien concerne   : {house_name} - {unit_label}) Tj
0 -30 Td
(Montant paye    : {amount} FCFA) Tj
0 -20 Td
(Mode de reglement: {payment_method.upper()}) Tj
0 -40 Td
(Ce document certifie le reglement valide conformement aux regles Xweto.) Tj
ET
endstream
endobj
xref
0 6
0000000000 65535 f 
0000000010 00000 n 
0000000069 00000 n 
0000000128 00000 n 
0000000257 00000 n 
0000000336 00000 n 
trailer << /Size 6 /Root 1 0 R >>
startxref
840
%%EOF
"""
    return content.encode("latin-1")
