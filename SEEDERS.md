# Seeders - Documentation

Ce document explique le système de seeders pour initialiser la base de données avec des données de test.

## Structure

Les seeders sont organisés dans le répertoire `app/seeders/` :

```
app/seeders/
├── __init__.py                 # Module initialization
├── base_seeder.py              # Classe abstraite de base
├── run_seeders.py              # Orchestrateur principal
├── user_seeder.py              # Utilisateurs
├── house_seeder.py             # Maisons, unités et règlements
├── entity_role_seeder.py       # Rôles contextuels
├── lease_seeder.py             # Bails et signatures
├── payment_seeder.py           # Paiements et portefeuilles
├── contribution_seeder.py      # Cotisations et nettoyage
├── meter_reading_seeder.py     # Relevés de compteurs
├── communication_seeder.py     # Annonces et notifications
├── social_seeder.py            # Posts sociaux
└── subscription_seeder.py      # Abonnements
```

## Utilisation

### Exécuter tous les seeders

```bash
python seed.py
```

### Exécuter les seeders depuis Python

```python
import asyncio
from app.seeders.run_seeders import run_all_seeders

asyncio.run(run_all_seeders())
```

## Données créées

### Utilisateurs (5 utilisateurs)

- **Alice** (00000000-0000-0000-0000-000000000001)
  - Rôle : Bailleur
  - Email : alice@example.com
  - Phone : +22899999991

- **Bob** (00000000-0000-0000-0000-000000000002)
  - Rôle : Locataire
  - Email : bob@example.com
  - Phone : +22899999992

- **Charlie** (00000000-0000-0000-0000-000000000003)
  - Rôle : Manager
  - Email : charlie@example.com
  - Phone : +22899999993

- **Diana** (00000000-0000-0000-0000-000000000004)
  - Rôle : Locataire
  - Email : diana@example.com
  - Phone : +22899999994

- **Eric** (00000000-0000-0000-0000-000000000005)
  - Rôle : Bailleur
  - Email : eric@example.com
  - Phone : +22899999995

*Tous les utilisateurs ont le password : `password123`*

### Maisons et Unités

#### Maison 1 - Villa Alice (Cocody)
- **Owner** : Alice
- **Unités** :
  - Chambre 1 (libre) - 50,000 XOF
  - Chambre 2 (occupée par Bob) - 55,000 XOF
  - Boutique (libre) - 100,000 XOF

#### Maison 2 - Immeuble Eric (Plateau)
- **Owner** : Eric
- **Unités** :
  - Apt 101 (occupée par Diana) - 60,000 XOF
  - Apt 102 (libre) - 60,000 XOF

### Bails

- **Bail 1** : Bob loue Chambre 2
  - Début : il y a 90 jours
  - Fin : dans 270 jours
  - Status : ACTIF
  - Loyer : 55,000 XOF

- **Bail 2** : Diana loue Apt 101
  - Début : il y a 90 jours
  - Fin : dans 270 jours
  - Status : ACTIF
  - Loyer : 60,000 XOF

### Paiements

**Portefeuille Alice** : 550,000 XOF
- 2 paiements reçus de Bob (110,000 XOF)
- 1 débit (60,000 XOF)

**Portefeuille Eric** : 600,000 XOF
- 2 paiements reçus de Diana (120,000 XOF)

### Cotisations

- **Cotisation 1** (Villa Alice) : Réparation du portail
  - Montant cible : 200,000 XOF
  - Collecté : 55,000 XOF
  - Status : OUVERTE

- **Cotisation 2** (Immeuble Eric) : Peinture des couloirs
  - Montant cible : 150,000 XOF
  - Collecté : 60,000 XOF
  - Status : CLOTUREE

### Relevés de Compteurs

- **Relevé 1** : Électricité (Bob) - 75,000 XOF
- **Relevé 2** : Eau (Bob) - 10,000 XOF
- **Relevé 3** : Électricité (Diana) - 105,000 XOF

### Annonces

- Maintenance électrique (Alice - NORMAL)
- Fermeture d'eau (Eric - URGENT)
- Nettoyage commun (Alice - NORMAL)

### Posts Sociaux

- **Post 1** : Bienvenue sur Xwétô (Alice)
- **Post 2** : Conseil d'état des lieux (Bob)
- **Post 3** : Story de biens (Eric)

Avec commentaires et réactions associés.

## Notes importantes

1. **Idempotence** : Les seeders vérient si les données existent déjà avant de les insérer. Si des données existent, le seeding est skippé.

2. **Ordre d'exécution** : Les seeders s'exécutent dans un ordre défini pour respecter les dépendances :
   - Utilisateurs
   - Maisons/Unités
   - Rôles contextuels
   - Bails
   - Paiements
   - Cotisations
   - Relevés
   - Communications
   - Posts sociaux
   - Abonnements

3. **UUIDs fixes** : Tous les UUIDs sont prédéfinis pour faciliter les tests et les références croisées.

4. **Dates relatives** : Les dates des entités (bails, paiements, etc.) sont basées sur `datetime.now()` pour rester cohérentes.

## Développement

### Ajouter un nouveau seeder

1. Créer un nouveau fichier `xxxxxème_seeder.py` dans `app/seeders/`
2. Hériter de `BaseSeeder`
3. Implémenter la méthode `async def seed(self)`
4. Ajouter le seeder à `run_seeders.py`

Exemple :

```python
from app.seeders.base_seeder import BaseSeeder

class MyTableSeeder(BaseSeeder):
    async def seed(self) -> None:
        # Vérifier si les données existent
        from sqlalchemy import select
        existing = await self.session.execute(select(MyTable))
        if existing.scalars().first():
            print("⏭️  Les données existent déjà, seeding skippé")
            return

        # Créer les données
        items = [MyTable(...), ...]
        for item in items:
            self.session.add(item)

        # Commit
        await self.commit()
        print(f"✅ {len(items)} items créés")
```

## Intégration dans FastAPI

Pour exécuter les seeders au démarrage en développement, modifier `app/main.py` :

```python
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Gestionnaire de cycle de vie."""
    logger.info("🚀 Démarrage...")
    
    # Exécuter les seeders en développement
    if settings.ENVIRONMENT == "development":
        from app.seeders.run_seeders import run_all_seeders
        try:
            await run_all_seeders()
        except Exception as exc:
            logger.error(f"Seeding échoué: {exc}")
    
    try:
        yield
    finally:
        logger.info("🛑 Arrêt...")
        await close_db()
```

## Troubleshooting

### "Les utilisateurs existent déjà, seeding skippé"

Cela signifie que les seeders ont déjà été exécutés. Pour recommencer :

```sql
-- Nettoyer toutes les tables (attention!)
TRUNCATE TABLE table1, table2, ... CASCADE;
```

Ou depuis Python :

```python
from sqlalchemy import text
from app.core.database import engine

async def reset_db():
    async with engine.begin() as conn:
        # Supprimer et recréer les tables
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
```
