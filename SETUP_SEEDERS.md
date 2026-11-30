# 🔧 Configuration - Seeders

## Configuration de l'environnement

### Fichier `.env` (Requis)

Assurez-vous que votre `.env` contient au minimum :

```env
# Variables obligatoires
PROJECT_NAME="Xweto Backend API"
API_V1_STR="/api/v1"
SECRET_KEY="your-secret-key-here"
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Base de données (REQUIS pour les seeders)
DATABASE_URL="postgresql+asyncpg://user:password@localhost:5432/xweto_db"

# Environnement (IMPORTANT pour les seeders)
ENVIRONMENT="development"  # ou "test"

# Autres (optionnels pour les seeders)
FEDAPAY_API_KEY="optional"
FEDAPAY_ENV="sandbox"
OCR_PROVIDER_API_KEY="optional"
SMS_PROVIDER_API_KEY="optional"
EMAIL_PROVIDER_API_KEY="optional"
```

## Pré-requis

### Base de données
```bash
# PostgreSQL doit être en cours d'exécution
# Assurez-vous que la base de données existe
createdb xweto_db
```

### Python
```bash
# Python 3.10+ requis
python --version  # Vérifier la version

# Dépendances installées
pip install -r requirements.txt
```

### Migrations
```bash
# Appliquer les migrations AVANT les seeders
alembic upgrade head
```

## Étapes de configuration

### 1. Base de données

#### Option A : PostgreSQL local
```bash
# Installer PostgreSQL si nécessaire
# macOS:
brew install postgresql

# Linux:
sudo apt-get install postgresql

# Windows:
# Télécharger depuis postgresql.org

# Démarrer le service
# macOS:
brew services start postgresql

# Linux:
sudo systemctl start postgresql

# Windows:
# Démarrer depuis Services Windows

# Créer la base de données
createdb xweto_db

# Vérifier la connexion
psql xweto_db
```

#### Option B : Docker
```bash
# Créer un conteneur PostgreSQL
docker run --name xweto-postgres \
  -e POSTGRES_DB=xweto_db \
  -e POSTGRES_PASSWORD=password \
  -p 5432:5432 \
  -d postgres:15

# Vérifier
docker ps | grep xweto-postgres
```

### 2. Variables d'environnement

```bash
# Copier le fichier exemple
cp .env.example .env

# Éditer .env avec vos valeurs
# IMPORTANT: DATABASE_URL doit être correct
DATABASE_URL="postgresql+asyncpg://postgres:password@localhost:5432/xweto_db"

# IMPORTANT: ENVIRONMENT doit être "development" ou "test"
ENVIRONMENT="development"
```

### 3. Dépendances Python

```bash
# Créer un environnement virtuel
python -m venv venv

# Activer l'environnement
# Linux/macOS:
source venv/bin/activate

# Windows:
venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt
```

### 4. Migrations Alembic

```bash
# Appliquer les migrations
alembic upgrade head

# Vérifier que les tables existent
psql xweto_db -c "\dt"
```

### 5. Exécuter les seeders

```bash
# Vérifier la configuration
python verify_seeders.py

# Exécuter les seeders
python seed.py
```

## Vérification

Après chaque étape, vérifiez :

```bash
# 1. Base de données
psql xweto_db -c "SELECT version();"

# 2. Migrations
psql xweto_db -c "\dt"

# 3. Configuration
python verify_seeders.py

# 4. Seeders
python seed.py

# 5. Données
psql xweto_db -c "SELECT COUNT(*) FROM users;"
```

## Dépannage

### "Connection refused"
```bash
# PostgreSQL n'est pas en cours d'exécution
# Démarrer PostgreSQL:
# macOS: brew services start postgresql
# Linux: sudo systemctl start postgresql
```

### "Database does not exist"
```bash
# Créer la base de données:
createdb xweto_db

# Ou vérifier la DATABASE_URL dans .env
```

### "Relation does not exist"
```bash
# Les migrations n'ont pas été appliquées
# Appliquer les migrations:
alembic upgrade head
```

### "No module named 'app'"
```bash
# Vous n'êtes pas dans le bon répertoire
cd xwheto_Backend

# Ou le répertoire n'est pas dans le Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

## Configuration avancée

### Auto-seed au démarrage (optionnel)

Pour exécuter les seeders automatiquement au démarrage de FastAPI :

1. Modifier `app/main.py` (voir MAIN_PY_INTEGRATION_EXAMPLE.md)
2. Ou modifier `app/seeders/seeders_config.py` :

```python
# app/seeders/seeders_config.py
class SeedersConfig:
    AUTO_SEED_ON_STARTUP = True
    AUTO_SEED_ENVIRONMENTS = ["development", "test"]
```

### Par environnement

#### Development
```env
ENVIRONMENT="development"
DATABASE_URL="postgresql+asyncpg://postgres:password@localhost:5432/xweto_db"
```
→ Seeders s'exécutent automatiquement

#### Test
```env
ENVIRONMENT="test"
DATABASE_URL="postgresql+asyncpg://postgres:password@localhost:5432/xweto_test_db"
```
→ Seeders s'exécutent automatiquement

#### Production
```env
ENVIRONMENT="production"
DATABASE_URL="postgresql+asyncpg://user:secure_password@production-host:5432/xweto_db"
```
→ Seeders NE s'exécutent JAMAIS

## Checklist de configuration

- [ ] PostgreSQL installé et en cours d'exécution
- [ ] Base de données créée (`createdb xweto_db`)
- [ ] Fichier `.env` copié et configuré
- [ ] DATABASE_URL correct dans `.env`
- [ ] ENVIRONMENT configuré sur "development"
- [ ] Python 3.10+ installé
- [ ] Environnement virtuel créé et activé
- [ ] Dépendances installées (`pip install -r requirements.txt`)
- [ ] Migrations appliquées (`alembic upgrade head`)
- [ ] `python verify_seeders.py` passe sans erreur
- [ ] `python seed.py` exécute avec succès

## Prochaines étapes

Une fois les seeders exécutés avec succès :

```bash
# 1. Démarrer le serveur
uvicorn app.main:app --reload

# 2. Accéder à l'API
# - API docs: http://localhost:8000/docs
# - Redoc: http://localhost:8000/redoc

# 3. Se connecter
# Email: alice@example.com
# Password: password123
```

## Ressources

- [README_SEEDERS.md](./README_SEEDERS.md) - Guide complet
- [SEEDERS.md](./SEEDERS.md) - Documentation détaillée
- [SEEDERS_QUICK_START.md](./SEEDING_QUICK_START.md) - Quick start
- [SEEDERS_INDEX.md](./SEEDERS_INDEX.md) - Navigation

## Support

Si vous rencontrez des problèmes :

1. Vérifiez la [Checklist](#checklist-de-configuration) ci-dessus
2. Consultez la section [Dépannage](#dépannage)
3. Exécutez `python verify_seeders.py` pour diagnostiquer
4. Consultez les logs pour les erreurs spécifiques

---

**Besoin d'aide ?** Consultez [SEEDERS_INDEX.md](./SEEDERS_INDEX.md) pour naviguer dans la documentation ! 🚀
