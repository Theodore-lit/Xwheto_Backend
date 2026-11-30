# Seeders Xwétô - Guide Complet

## 🎯 Objectif

Les seeders sont des scripts Python qui **peuplent automatiquement votre base de données** avec des données de test réalistes et complètes. Cela vous permet de :

- ✅ Commencer le développement immédiatement sans créer d'utilisateurs manuellement
- ✅ Tester l'API avec des données réelles
- ✅ Avoir des scénarios de test cohérents et reproductibles
- ✅ Démontrer la plateforme avec des données existantes

## 🚀 Démarrage rapide

### Étape 1 : Exécuter les seeders

```bash
cd xwheto_Backend
python seed.py
```

C'est tout ! Les seeders vont :
1. Vérifier que la base de données existe
2. Créer tous les utilisateurs, maisons, bails, etc.
3. Vous informer de la progression

### Étape 2 : Se connecter avec les crédentiales de test

```
Email : alice@example.com
Password : password123
```

Les autres utilisateurs :
- bob@example.com / password123
- charlie@example.com / password123
- diana@example.com / password123
- eric@example.com / password123

## 📁 Structure

```
xwheto_Backend/
├── app/
│   └── seeders/              ← Tous les seeders
│       ├── __init__.py
│       ├── base_seeder.py          # Classe abstraite
│       ├── run_seeders.py          # Orchestrateur
│       ├── seeders_config.py       # Configuration
│       ├── user_seeder.py          # Utilisateurs
│       ├── house_seeder.py         # Maisons
│       ├── entity_role_seeder.py   # Rôles
│       ├── lease_seeder.py         # Bails
│       ├── payment_seeder.py       # Paiements
│       ├── contribution_seeder.py  # Cotisations
│       ├── meter_reading_seeder.py # Compteurs
│       ├── communication_seeder.py # Annonces
│       ├── social_seeder.py        # Posts
│       └── subscription_seeder.py  # Abonnements
│
├── seed.py                   # Script CLI
├── verify_seeders.py         # Vérification
├── SEEDERS.md               # Doc complète
├── SEEDING_QUICK_START.md   # Quick start
└── README_SEEDERS.md        # Ce fichier
```

## 📊 Données créées

### Utilisateurs (5)
- **Alice** - Bailleur (Villa Cocody)
- **Bob** - Locataire de Alice
- **Charlie** - Manager d'Alice
- **Diana** - Locataire d'Eric
- **Eric** - Bailleur (Immeuble Plateau)

### Immobilier
- 2 maisons
- 5 unités (chambres, boutiques)
- 2 bails actifs
- Règlements intérieurs

### Finances
- 2 portefeuilles (total : 1.15M XOF)
- 4 paiements de loyers
- 5 transactions bancaires

### Opérations
- 2 cotisations collectives
- 3 tours de nettoyage
- 3 relevés de compteurs
- 2 factures mensuelles

### Communications
- 3 annonces aux locataires
- 3 posts sociaux
- 3 commentaires et réactions

### Plus
- Abonnements (gratuit, pro, premium)

## 🔄 Workflow recommandé

### Développement local
```bash
# 1. Initialiser la base de données
alembic upgrade head

# 2. Exécuter les seeders
python seed.py

# 3. Démarrer le serveur
uvicorn app.main:app --reload
```

### Tests
Les seeders s'exécutent automatiquement au démarrage de la suite de tests.

### Production
🚫 **Jamais de seeders en production !**
Utilisez les migrations Alembic pour préparer les données.

## 🛠️ Utilisation avancée

### Vérifier la configuration
```bash
python verify_seeders.py
```

### Exécuter un seeder spécifique
```python
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal
from app.seeders.user_seeder import UserSeeder

async def seed_users():
    async with AsyncSessionLocal() as session:
        seeder = UserSeeder(session)
        await seeder.seed()

asyncio.run(seed_users())
```

### Réinitialiser les données
```bash
# 1. Supprimer les migrations
rm -rf alembic/versions/*.py

# 2. Réappliquer les migrations
alembic upgrade head

# 3. Re-seeder
python seed.py
```

### Auto-seed au démarrage
Modifier `app/main.py` (voir `MAIN_PY_INTEGRATION_EXAMPLE.md`)

## ⚙️ Configuration

### Fichier : `app/seeders/seeders_config.py`

```python
class SeedersConfig:
    # Activer les seeders automatiquement
    AUTO_SEED_ON_STARTUP = True
    
    # Environnements concernés
    AUTO_SEED_ENVIRONMENTS = ["development", "test"]
    
    # Verbosité
    VERBOSE = True
```

Modifier selon vos besoins.

## 🧪 Tests

### Vérifier que tout fonctionne
```bash
python verify_seeders.py
```

Output attendu :
```
🚀 Vérification des Seeders
==================================================
🔍 Vérification des imports...
✅ Tous les imports sont OK
🔍 Vérification de la structure...
✅ UserSeeder
✅ HouseSeeder
... (10 seeders total)
✅ Structure OK
📊 Informations des seeders:
...
✅ Tous les vérifications sont passées !
```

## 🐛 Dépannage

### "Les utilisateurs existent déjà"
C'est normal ! Les seeders ne créent les données qu'une fois.
Les autres exécutions sont skippées (idempotentes).

### Réinitialiser complètement
```python
from sqlalchemy import text
from app.core.database import engine, Base

async def reset():
    async with engine.begin() as conn:
        # Supprimer toutes les tables
        await conn.run_sync(Base.metadata.drop_all)
        # Recréer toutes les tables
        await conn.run_sync(Base.metadata.create_all)
```

### Seeders ne s'exécutent pas
1. Vérifiez que `ENVIRONMENT` est "development" ou "test"
2. Vérifiez que `AUTO_SEED_ON_STARTUP = True`
3. Vérifiez les logs pour les erreurs

## 📖 Documentation

| Document | Contenu |
|----------|---------|
| `SEEDERS_SUMMARY.md` | Vue d'ensemble complète |
| `SEEDERS.md` | Documentation détaillée |
| `SEEDING_QUICK_START.md` | Démarrage rapide |
| `MAIN_PY_INTEGRATION_EXAMPLE.md` | Exemples d'intégration |
| `README_SEEDERS.md` | Ce fichier |

## 🧩 Architecture

```
BaseSeeder (classe abstraite)
    ↓
    ├─→ UserSeeder
    ├─→ HouseSeeder
    ├─→ EntityRoleSeeder
    ├─→ LeaseSeeder
    ├─→ PaymentSeeder
    ├─→ ContributionSeeder
    ├─→ MeterReadingSeeder
    ├─→ CommunicationSeeder
    ├─→ SocialSeeder
    └─→ SubscriptionSeeder
            ↓
      run_all_seeders() ← Orchestrateur
            ↓
       seed.py ← CLI
```

## 💡 Points clés

✅ **Idempotentes** - Peuvent s'exécuter plusieurs fois
✅ **Ordonnées** - Respectent les dépendances
✅ **Sûres** - Transactions avec rollback en cas d'erreur
✅ **Documentées** - Chaque seeder expliqué
✅ **Testées** - Tous les imports et structures vérifiés

## 🎓 Pour apprendre

1. Examinez `app/seeders/base_seeder.py` pour la structure de base
2. Examinez `app/seeders/user_seeder.py` pour un exemple simple
3. Examinez `app/seeders/payment_seeder.py` pour des relations complexes
4. Modifiez un seeder pour ajouter vos propres données

## 📞 Support

Pour des questions ou problèmes :
1. Consultez la doc complète (`SEEDERS.md`)
2. Vérifiez les imports (`verify_seeders.py`)
3. Consultez les logs pour les erreurs
4. Vérifiez la configuration (`seeders_config.py`)

---

**Bon développement ! 🚀**
