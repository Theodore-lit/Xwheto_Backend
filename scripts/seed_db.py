"""Script de Seed pour la base de données Xwétô (FastAPI / PostgreSQL).

Ce script peuple la base avec des données cohérentes et complètes
alignées avec les maquettes et écrans du Frontend Mobile (Theodore Lima,
Villa Cocotiers, Résidence Les Filaos, Immeuble Le Manguier, unités,
baux actifs, relevés SBEE/SONEB, cotisations et planning de salubrité).
"""

import asyncio
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal, engine, Base
from app.core.security import get_password_hash
from app.models.enums import (
    ContributionPaymentStatus,
    ContributionStatus,
    EntityType,
    InvoiceStatus,
    LeaseStatus,
    MeterType,
    ReadingValidationStatus,
    RoleStatus,
    RoleType,
    TurnStatus,
    UnitStatus,
    UnitType,
    UserStatus,
)
from app.models.house import House, HouseRule, HouseRuleAcceptance, Unit
from app.models.lease import Lease, LeaseSignature
from app.models.meter_reading import Invoice, MeterReading
from app.models.contribution import CleaningSchedule, CleaningTurn, Contribution, ContributionPayment
from app.models.user import EntityRole, User


async def seed_data() -> None:
    print("🚀 Démarrage du Seeder Xwétô...")

    # Création des tables si elles n'existent pas
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        # 1. Vérification si les données existent déjà
        res = await session.execute(select(User).where(User.phone == "+22997105484"))
        existing_user = res.scalar_one_or_none()

        if existing_user:
            print("ℹ️ Les données de test existent déjà (Utilisateur principal détecté).")
            print("Pour réinitialiser complètement, videz les tables ou lancez une migration propre.")
            return

        print("👤 Création des utilisateurs...")
        # Mot de passe par défaut pour tous les comptes de test : Password123!
        pwd_hash = get_password_hash("Password123!")

        # 1.1 Utilisateur Principal (Theodore Lima - Bailleur & Résident)
        theodore = User(
            id=uuid.uuid4(),
            full_name="Theodore Lima",
            phone="+22997105484",
            email="theodore.lima@xweto.bj",
            password_hash=pwd_hash,
            photo_url="https://images.unsplash.com/photo-1534528741775-53994a69daeb?q=80&w=200&auto=format&fit=crop",
            preferred_language="fr",
            profile_completed=True,
            status=UserStatus.ACTIF,
            phone_verified_at=datetime.now(timezone.utc),
            email_verified_at=datetime.now(timezone.utc),
        )

        # 1.2 Bailleur Partenaire (Christian Akindès)
        christian = User(
            id=uuid.uuid4(),
            full_name="M. Christian Akindès",
            phone="+22997000001",
            email="christian.akindes@xweto.bj",
            password_hash=pwd_hash,
            photo_url="https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=200",
            preferred_language="fr",
            profile_completed=True,
            status=UserStatus.ACTIF,
            phone_verified_at=datetime.now(timezone.utc),
        )

        # 1.3 Bailleur Partenaire (Nadia Houngbo)
        nadia = User(
            id=uuid.uuid4(),
            full_name="Mme Nadia Houngbo",
            phone="+22997000002",
            email="nadia.houngbo@xweto.bj",
            password_hash=pwd_hash,
            photo_url="https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=200",
            preferred_language="fr",
            profile_completed=True,
            status=UserStatus.ACTIF,
            phone_verified_at=datetime.now(timezone.utc),
        )

        # 1.4 Locataire 1 (Koffi Agbodjan)
        koffi = User(
            id=uuid.uuid4(),
            full_name="Koffi Agbodjan",
            phone="+22997458800",
            email="koffi.agbodjan@xweto.bj",
            password_hash=pwd_hash,
            photo_url="https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=200",
            preferred_language="fr",
            profile_completed=True,
            status=UserStatus.ACTIF,
            phone_verified_at=datetime.now(timezone.utc),
        )

        # 1.5 Locataire 2 (Amina Bello)
        amina = User(
            id=uuid.uuid4(),
            full_name="Amina Bello",
            phone="+22997000003",
            email="amina.bello@xweto.bj",
            password_hash=pwd_hash,
            photo_url="https://images.unsplash.com/photo-1531746020798-e6953c6e8e04?w=200",
            preferred_language="fr",
            profile_completed=True,
            status=UserStatus.ACTIF,
            phone_verified_at=datetime.now(timezone.utc),
        )

        session.add_all([theodore, christian, nadia, koffi, amina])
        await session.flush()

        print("🏡 Création des propriétés (Maisons / Immeubles)...")
        # 2.1 Villa Cocotiers (Haie Vive)
        villa_cocotiers = House(
            id=uuid.uuid4(),
            owner_user_id=theodore.id,
            name="Villa Cocotiers",
            address="Haie Vive, Cotonou · Rue 380",
            city="Cotonou",
            photo_url="https://images.unsplash.com/photo-1600585154340-be6161a56a0c?q=80&w=800&auto=format&fit=crop",
        )

        # 2.2 Résidence Les Filaos (Fidjrossè Plage)
        residence_filaos = House(
            id=uuid.uuid4(),
            owner_user_id=theodore.id,
            name="Résidence Les Filaos",
            address="Fidjrossè Plage, Cotonou",
            city="Cotonou",
            photo_url="https://images.unsplash.com/photo-1512917774080-9991f1c4c750?q=80&w=800&auto=format&fit=crop",
        )

        # 2.3 Immeuble Le Manguier (Cadjehoun)
        immeuble_manguier = House(
            id=uuid.uuid4(),
            owner_user_id=theodore.id,
            name="Immeuble Le Manguier",
            address="Cadjehoun, Cotonou",
            city="Cotonou",
            photo_url="https://images.unsplash.com/photo-1580587771525-78b9dba3b914?q=80&w=800&auto=format&fit=crop",
        )

        # 2.4 Pavillon Marina (Maison de Christian où Theodore loue l'Unité A1)
        pavillon_marina = House(
            id=uuid.uuid4(),
            owner_user_id=christian.id,
            name="Villa Cocotiers Résidence",
            address="Haie Vive, Cotonou (Bénin)",
            city="Cotonou",
            photo_url="https://images.unsplash.com/photo-1564013799919-ab600027ffc6?q=80&w=600&auto=format&fit=crop",
        )

        session.add_all([villa_cocotiers, residence_filaos, immeuble_manguier, pavillon_marina])
        await session.flush()

        # Attribution des rôles contextuels BAILLEUR sur les maisons
        role_bailleur_1 = EntityRole(
            user_id=theodore.id,
            entity_type=EntityType.HOUSE,
            entity_id=villa_cocotiers.id,
            role=RoleType.BAILLEUR,
            status=RoleStatus.ACTIF,
        )
        role_bailleur_2 = EntityRole(
            user_id=theodore.id,
            entity_type=EntityType.HOUSE,
            entity_id=residence_filaos.id,
            role=RoleType.BAILLEUR,
            status=RoleStatus.ACTIF,
        )
        role_bailleur_3 = EntityRole(
            user_id=theodore.id,
            entity_type=EntityType.HOUSE,
            entity_id=immeuble_manguier.id,
            role=RoleType.BAILLEUR,
            status=RoleStatus.ACTIF,
        )
        role_bailleur_christian = EntityRole(
            user_id=christian.id,
            entity_type=EntityType.HOUSE,
            entity_id=pavillon_marina.id,
            role=RoleType.BAILLEUR,
            status=RoleStatus.ACTIF,
        )
        session.add_all([role_bailleur_1, role_bailleur_2, role_bailleur_3, role_bailleur_christian])

        print("🚪 Création des unités locatives...")
        # Unités Villa Cocotiers
        unit_a1 = Unit(
            id=uuid.uuid4(),
            house_id=villa_cocotiers.id,
            type=UnitType.CHAMBRE,
            label="A1 · Appartement 3P",
            status=UnitStatus.OCCUPEE,
            rent_amount=Decimal("250000"),
            deposit_amount=Decimal("750000"),
            advance_amount=Decimal("750000"),
            extra_fees=Decimal("15000"),
            notice_period_days=90,
        )
        unit_a2 = Unit(
            id=uuid.uuid4(),
            house_id=villa_cocotiers.id,
            type=UnitType.CHAMBRE,
            label="A2 · Studio Meublé",
            status=UnitStatus.OCCUPEE,
            rent_amount=Decimal("180000"),
            deposit_amount=Decimal("540000"),
            advance_amount=Decimal("540000"),
            extra_fees=Decimal("10000"),
            notice_period_days=90,
        )
        unit_b1 = Unit(
            id=uuid.uuid4(),
            house_id=villa_cocotiers.id,
            type=UnitType.BOUTIQUE,
            label="B1 · Boutique com.",
            status=UnitStatus.OCCUPEE,
            rent_amount=Decimal("220000"),
            deposit_amount=Decimal("660000"),
            advance_amount=Decimal("660000"),
            extra_fees=Decimal("15000"),
            notice_period_days=90,
        )
        unit_b2 = Unit(
            id=uuid.uuid4(),
            house_id=villa_cocotiers.id,
            type=UnitType.ESPACE_LIBRE,
            label="B2 · Espace Bureau",
            status=UnitStatus.LIBRE,
            rent_amount=Decimal("120000"),
            deposit_amount=Decimal("360000"),
            advance_amount=Decimal("360000"),
            extra_fees=Decimal("10000"),
            notice_period_days=90,
        )

        # Unité où Theodore Lima est Locataire (chez Christian)
        unit_loc_theodore = Unit(
            id=uuid.uuid4(),
            house_id=pavillon_marina.id,
            type=UnitType.CHAMBRE,
            label="Unité A1",
            status=UnitStatus.OCCUPEE,
            rent_amount=Decimal("250000"),
            deposit_amount=Decimal("750000"),
            advance_amount=Decimal("750000"),
            extra_fees=Decimal("15000"),
            notice_period_days=90,
        )

        session.add_all([unit_a1, unit_a2, unit_b1, unit_b2, unit_loc_theodore])
        await session.flush()

        print("📜 Création des baux numériques (Leases)...")
        # Bail 1 : Koffi Agbodjan dans Villa Cocotiers A1
        today = date.today()
        start_date_1 = date(2024, 1, 15)
        end_date_1 = date(2025, 1, 14)

        lease_koffi = Lease(
            id=uuid.uuid4(),
            unit_id=unit_a1.id,
            tenant_user_id=koffi.id,
            start_date=start_date_1,
            end_date=end_date_1,
            status=LeaseStatus.ACTIF,
            rent_amount=Decimal("250000"),
            deposit_amount=Decimal("750000"),
            advance_amount=Decimal("750000"),
            extra_fees=Decimal("15000"),
            notice_period_days=90,
            pdf_url="https://andf.bj/leases/cert-xw-2024-a1.pdf",
        )

        # Bail 2 : Amina Bello dans Villa Cocotiers A2
        lease_amina = Lease(
            id=uuid.uuid4(),
            unit_id=unit_a2.id,
            tenant_user_id=amina.id,
            start_date=date(2024, 2, 1),
            end_date=date(2025, 1, 31),
            status=LeaseStatus.ACTIF,
            rent_amount=Decimal("180000"),
            deposit_amount=Decimal("540000"),
            advance_amount=Decimal("540000"),
            extra_fees=Decimal("10000"),
            notice_period_days=90,
        )

        # Bail 3 : Theodore Lima comme locataire dans l'Unité A1 de Christian
        lease_theodore = Lease(
            id=uuid.uuid4(),
            unit_id=unit_loc_theodore.id,
            tenant_user_id=theodore.id,
            start_date=date(2023, 11, 1),
            end_date=date(2025, 10, 31),
            status=LeaseStatus.ACTIF,
            rent_amount=Decimal("250000"),
            deposit_amount=Decimal("750000"),
            advance_amount=Decimal("750000"),
            extra_fees=Decimal("15000"),
            notice_period_days=90,
            pdf_url="https://andf.bj/leases/cert-xw-8824.pdf",
        )

        session.add_all([lease_koffi, lease_amina, lease_theodore])
        await session.flush()

        # Attribution des rôles contextuels LOCATAIRE
        role_loc_koffi = EntityRole(
            user_id=koffi.id,
            entity_type=EntityType.UNIT,
            entity_id=unit_a1.id,
            role=RoleType.LOCATAIRE,
            status=RoleStatus.ACTIF,
        )
        role_loc_amina = EntityRole(
            user_id=amina.id,
            entity_type=EntityType.UNIT,
            entity_id=unit_a2.id,
            role=RoleType.LOCATAIRE,
            status=RoleStatus.ACTIF,
        )
        role_loc_theodore = EntityRole(
            user_id=theodore.id,
            entity_type=EntityType.UNIT,
            entity_id=unit_loc_theodore.id,
            role=RoleType.LOCATAIRE,
            status=RoleStatus.ACTIF,
        )
        session.add_all([role_loc_koffi, role_loc_amina, role_loc_theodore])

        print("⚡ Enregistrement des compteurs & index (SBEE / SONEB)...")
        reading_sbee = MeterReading(
            id=uuid.uuid4(),
            unit_id=unit_a1.id,
            submitted_by_user_id=koffi.id,
            meter_type=MeterType.ELECTRICITE,
            current_value=Decimal("4892.5"),
            previous_value=Decimal("4650.0"),
            reading_date=date(2025, 2, 1),
            status=ReadingValidationStatus.VALIDE,
            validated_by_user_id=theodore.id,
            validated_at=datetime.now(timezone.utc),
            photo_url="https://images.unsplash.com/photo-1558494949-ef010cbdcc31?w=400",
        )

        reading_soneb = MeterReading(
            id=uuid.uuid4(),
            unit_id=unit_a1.id,
            submitted_by_user_id=koffi.id,
            meter_type=MeterType.EAU,
            current_value=Decimal("128.4"),
            previous_value=Decimal("115.0"),
            reading_date=date(2025, 2, 1),
            status=ReadingValidationStatus.VALIDE,
            validated_by_user_id=theodore.id,
            validated_at=datetime.now(timezone.utc),
            photo_url="https://images.unsplash.com/photo-1584905066893-7d5c142ba4e1?w=400",
        )
        session.add_all([reading_sbee, reading_soneb])

        print("🧹 Cotisations collectives & Planning de salubrité...")
        # Cotisation Vidange de Fosse
        contrib_vidange = Contribution(
            id=uuid.uuid4(),
            house_id=villa_cocotiers.id,
            created_by=theodore.id,
            title="Cotisation Vidange de Fosse & Salubrité",
            description="Vidange annuelle et traitement assainissement des parties communes",
            amount_per_unit=Decimal("25000"),
            due_date=date.today() + timedelta(days=20),
            status=ContributionStatus.OUVERTE,
        )
        session.add(contrib_vidange)
        await session.flush()

        contrib_pay_koffi = ContributionPayment(
            id=uuid.uuid4(),
            contribution_id=contrib_vidange.id,
            unit_id=unit_a1.id,
            user_id=koffi.id,
            amount=Decimal("25000"),
            status=ContributionPaymentStatus.PAYE,
            paid_at=datetime.now(timezone.utc),
            payment_method="MoMo",
        )
        session.add(contrib_pay_koffi)

        # Calendrier de salubrité
        cleaning_sched = CleaningSchedule(
            id=uuid.uuid4(),
            house_id=villa_cocotiers.id,
            frequency="hebdomadaire",
            spaces=["Cour principale", "Couloir RDC", "Portail et devanture"],
        )
        session.add(cleaning_sched)
        await session.flush()

        cleaning_turn_1 = CleaningTurn(
            id=uuid.uuid4(),
            cleaning_schedule_id=cleaning_sched.id,
            unit_id=unit_a1.id,
            scheduled_date=date.today() + timedelta(days=2),
            status=TurnStatus.A_FAIRE,
        )
        session.add(cleaning_turn_1)

        # Validation de l'ensemble de la transaction
        await session.commit()
        print("✅ Seeding terminé avec succès !")
        print(f"👉 Utilisateur principal : theodore.lima@xweto.bj / +22997105484 (Mot de passe: Password123!)")
        print(f"👉 4 Propriétés, 5 Unités locatives, 3 Baux actifs certifiés ANDF créés.")


if __name__ == "__main__":
    asyncio.run(seed_data())
