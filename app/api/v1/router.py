"""Routeur principal API v1 agrégeant tous les endpoints de domaines."""
from fastapi import APIRouter

from app.api.v1.endpoints import (
    ai,
    auth,
    cleaning,
    contributions,
    disputes,
    houses,
    leases,
    legal_and_settings,
    meter_readings,
    notifications,
    payments,
    social_and_subscriptions,
    sync,
    units,
)

api_router = APIRouter()

# 1. Module Authentification & Profils
api_router.include_router(auth.router, prefix="/auth", tags=["Authentification"])

# 2. Module B — Maisons & Unités
api_router.include_router(houses.router, prefix="/houses", tags=["Maisons"])
api_router.include_router(units.router, prefix="/units", tags=["Unités"])

# 3. Module C — Baux & Signatures
api_router.include_router(leases.router, prefix="/leases", tags=["Baux"])

# 4. Module D — Relevés de compteurs & Factures
api_router.include_router(meter_readings.router, prefix="/meter-readings", tags=["Relevés d'index"])

# 5. Module E — Cotisations collectives
api_router.include_router(contributions.router, prefix="/contributions", tags=["Cotisations"])

# 6. Module F — Salubrité
api_router.include_router(cleaning.router, prefix="/cleaning", tags=["Salubrité"])

# 7. Module G — Annonces & Notifications
api_router.include_router(notifications.router, prefix="/notifications", tags=["Notifications & Annonces"])

# 8. Module G — Litiges & Médiation IA
api_router.include_router(disputes.router, prefix="/disputes", tags=["Litiges & Xwétô-Assist"])

# 9. Modules I & L — Paiements, Portefeuille, Retraits & Déductions
api_router.include_router(payments.router, prefix="/payments", tags=["Paiements & Portefeuille"])

# 10. Module H — Assistant IA Xwétô-Assist
api_router.include_router(ai.router, prefix="/ai", tags=["Xwétô-Assist (IA)"])

# 11. Module M — Synchronisation hors-ligne
api_router.include_router(sync.router, prefix="/sync", tags=["Synchronisation Offline"])

# 12. Modules J & K — Contenu social, Modération, Certifications & Abonnements
api_router.include_router(social_and_subscriptions.router, prefix="/social", tags=["Social & Abonnements"])

# 13. Module N — Documents Légaux & Paramètres du site
api_router.include_router(legal_and_settings.router, tags=["Documents Légaux & Paramètres"])
