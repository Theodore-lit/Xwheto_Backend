"""Seeder pour les maisons et unités."""
import uuid
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import UnitStatus, UnitType
from app.models.house import House, Unit, HouseRule
from app.seeders.base_seeder import BaseSeeder


class HouseSeeder(BaseSeeder):
    """Seeder pour créer les maisons et unités de test."""

    async def seed(self) -> None:
        """Crée les maisons et unités."""
        from datetime import datetime, timezone

        # Vérifier si des maisons existent déjà
        existing = await self.session.execute(select(House))
        if existing.scalars().first():
            print("[SKIP]  Les maisons existent déjà, seeding skippé")
            return

        houses = [
            House(
                id=uuid.UUID("10000000-0000-0000-0000-000000000001"),
                owner_user_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),  # Alice
                name="Villa Alice - Cocody",
                address="123 Rue de la Paix, Cocody",
                city="Abidjan",
                photo_url="https://via.placeholder.com/400x300?text=Villa+Cocody",
            ),
            House(
                id=uuid.UUID("10000000-0000-0000-0000-000000000002"),
                owner_user_id=uuid.UUID("00000000-0000-0000-0000-000000000005"),  # Eric
                name="Immeuble Eric - Plateau",
                address="456 Avenue de la République, Plateau",
                city="Abidjan",
                photo_url="https://via.placeholder.com/400x300?text=Immeuble+Plateau",
            ),
        ]

        for house in houses:
            self.session.add(house)

        units = [
            # Unités de la villa Alice
            Unit(
                id=uuid.UUID("20000000-0000-0000-0000-000000000001"),
                house_id=uuid.UUID("10000000-0000-0000-0000-000000000001"),
                type=UnitType.CHAMBRE,
                label="Chambre 1 - RDC",
                status=UnitStatus.LIBRE,
                rent_amount=Decimal("50000"),
                deposit_amount=Decimal("150000"),
                advance_amount=Decimal("50000"),
                extra_fees=Decimal("5000"),
                notice_period_days=30,
            ),
            Unit(
                id=uuid.UUID("20000000-0000-0000-0000-000000000002"),
                house_id=uuid.UUID("10000000-0000-0000-0000-000000000001"),
                type=UnitType.CHAMBRE,
                label="Chambre 2 - 1er Étage",
                status=UnitStatus.OCCUPEE,
                rent_amount=Decimal("55000"),
                deposit_amount=Decimal("165000"),
                advance_amount=Decimal("55000"),
                extra_fees=Decimal("5000"),
                notice_period_days=30,
            ),
            Unit(
                id=uuid.UUID("20000000-0000-0000-0000-000000000003"),
                house_id=uuid.UUID("10000000-0000-0000-0000-000000000001"),
                type=UnitType.BOUTIQUE,
                label="Boutique RDC",
                status=UnitStatus.LIBRE,
                rent_amount=Decimal("100000"),
                deposit_amount=Decimal("300000"),
                advance_amount=Decimal("100000"),
                extra_fees=Decimal("10000"),
                notice_period_days=30,
            ),
            # Unités de l'immeuble Eric
            Unit(
                id=uuid.UUID("20000000-0000-0000-0000-000000000004"),
                house_id=uuid.UUID("10000000-0000-0000-0000-000000000002"),
                type=UnitType.CHAMBRE,
                label="Apt 101",
                status=UnitStatus.OCCUPEE,
                rent_amount=Decimal("60000"),
                deposit_amount=Decimal("180000"),
                advance_amount=Decimal("60000"),
                extra_fees=Decimal("5000"),
                notice_period_days=30,
            ),
            Unit(
                id=uuid.UUID("20000000-0000-0000-0000-000000000005"),
                house_id=uuid.UUID("10000000-0000-0000-0000-000000000002"),
                type=UnitType.CHAMBRE,
                label="Apt 102",
                status=UnitStatus.LIBRE,
                rent_amount=Decimal("60000"),
                deposit_amount=Decimal("180000"),
                advance_amount=Decimal("60000"),
                extra_fees=Decimal("5000"),
                notice_period_days=30,
            ),
        ]

        for unit in units:
            self.session.add(unit)

        # Créer des règlements intérieurs
        rules = [
            HouseRule(
                id=uuid.UUID("30000000-0000-0000-0000-000000000001"),
                house_id=uuid.UUID("10000000-0000-0000-0000-000000000001"),
                version=1,
                content="""
RÈGLEMENT INTÉRIEUR - VILLA ALICE COCODY

1. RESPECT DES LIEUX
   - Les locataires doivent maintenir les unités en bon état
   - Les réparations causées par négligence sont à charge du locataire

2. NUISANCES SONORES
   - Aucune musique après 22h
   - Interdiction d'activités bruyantes le dimanche

3. STATIONNEMENT
   - Les véhicules doivent être stationnés dans les emplacements désignés
   - Aucun stationnement sur les pelouses

4. SÉCURITÉ
   - Fermer toutes les portes à clé
   - Signaler tout problème de sécurité immédiatement

5. PAIEMENT DES LOYERS
   - Les loyers doivent être payés avant le 5 de chaque mois
   - Retard entraîne des frais
                """,
                published_at=datetime.now(timezone.utc),
            ),
            HouseRule(
                id=uuid.UUID("30000000-0000-0000-0000-000000000002"),
                house_id=uuid.UUID("10000000-0000-0000-0000-000000000002"),
                version=1,
                content="""
RÈGLEMENT INTÉRIEUR - IMMEUBLE ERIC PLATEAU

1. RESPECTER LES PARTIES COMMUNES
   - Tenir propres couloirs et escaliers
   - Interdiction de stocker des objets dans les communs

2. HYGIÈNE
   - Les ordures ménagères doivent être sorties les jours prévus
   - Interdiction de jeter de la saleté par les fenêtres

3. EAU ET ÉLECTRICITÉ
   - Utilisation raisonnable des ressources
   - Réparer les fuites signalées immédiatement

4. VISITEURS
   - Les visiteurs sont autorisés jusqu'à 23h
   - Les séjours prolongés doivent être notifiés
                """,
                published_at=datetime.now(timezone.utc),
            ),
        ]

        for rule in rules:
            self.session.add(rule)

        await self.commit()
        print(f"[OK] {len(houses)} maisons et {len(units)} unités créées")
