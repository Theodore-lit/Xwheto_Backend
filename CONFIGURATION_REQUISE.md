# ⚙️ Configuration requise pour les Seeders

## 🔴 Problème détecté

Tu as essayé d'exécuter `python seed.py` mais il y a un problème. Voici comment le résoudre.

---

## ✅ Checklist de configuration

### 1. PostgreSQL

**Vérifier que PostgreSQL est en cours d'exécution :**

#### Windows
```bash
# Vérifier le statut
psql --version

# Si PostgreSQL n'est pas lancé, aller à:
# Services → PostgreSQL → Démarrer
# Ou utiliser pgAdmin
```

#### macOS
```bash
# Vérifier et démarrer
brew services list
brew services start postgresql
```

#### Linux
```bash
# Vérifier et démarrer
sudo systemctl status postgresql
sudo systemctl start postgresql
```

### 2. Base de données

**Créer la base de données :**

```bash
# Créer la base de données
createdb xweto_db

# Vérifier qu'elle existe
psql -l | grep xweto_db
```

### 3. Configuration .env

**Vérifier que .env est bien configuré :**

```bash
# Afficher la DATABASE_URL
cat .env | grep DATABASE_URL
```

**Devrait ressembler à :**
```
DATABASE_URL="postgresql+asyncpg://postgres:password@localhost:5432/xweto_db"
```

Si ce n'est pas correct, modifier `.env` :

```bash
# Éditer le fichier
nano .env
```

### 4. Migrations Alembic

**Appliquer les migrations :**

```bash
cd xwheto_Backend
alembic upgrade head
```

Vérifier que les tables existent :

```bash
psql xweto_db -c "\dt"
```

### 5. Dépendances Python

**Installer les dépendances :**

```bash
cd xwheto_Backend

# Créer un environnement virtuel (si pas déjà fait)
python -m venv venv

# Activer l'environnement
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Installer les dépendances
pip install -r requirements.txt
```

---

## 🚀 Après la configuration

Une fois tout configuré, exécutez :

```bash
python verify_seeders.py  # Vérifier la configuration
python seed.py             # Exécuter les seeders
```

---

## ❓ Troubleshooting

### "psql : commande non trouvée"
PostgreSQL n'est pas installé ou pas dans le PATH.
→ Installer PostgreSQL depuis postgresql.org

### "connection refused"
PostgreSQL n'est pas en cours d'exécution.
→ Démarrer le service PostgreSQL

### "database 'xweto_db' does not exist"
La base de données n'existe pas.
→ Exécuter : `createdb xweto_db`

### "relation 'users' does not exist"
Les migrations n'ont pas été appliquées.
→ Exécuter : `alembic upgrade head`

### "ModuleNotFoundError"
Les dépendances Python ne sont pas installées.
→ Exécuter : `pip install -r requirements.txt`

### La commande `seed.py` semble bloquée
La base de données est inaccessible.
→ Vérifier que PostgreSQL est lancé et accessible

---

## 📝 Configuration complète (étapes recommandées)

```bash
# 1. Installer PostgreSQL (si nécessaire)
# → Voir les instructions ci-dessus par système d'exploitation

# 2. Démarrer PostgreSQL
# → Voir les instructions ci-dessus par système d'exploitation

# 3. Créer la base de données
createdb xweto_db

# 4. Naviguer au backend
cd xwheto_Backend

# 5. Créer l'environnement virtuel
python -m venv venv

# 6. Activer l'environnement virtuel
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 7. Installer les dépendances
pip install -r requirements.txt

# 8. Appliquer les migrations
alembic upgrade head

# 9. Vérifier la configuration
python verify_seeders.py

# 10. Exécuter les seeders
python seed.py
```

---

## ✅ Vérifications finales

Avant de lancer `python seed.py`, vérifiez :

```bash
# 1. PostgreSQL est accessible
psql -V

# 2. La base de données existe
psql -l | grep xweto_db

# 3. Les tables existent
psql xweto_db -c "\dt" | head

# 4. Les seeders sont vérifiés
python verify_seeders.py

# Tout doit montrer ✅
```

---

## 🎯 Prochaines étapes

Une fois tout configuré :

```bash
python seed.py
# Attend ~1 seconde
# ✅ 50+ objets créés
# ✅ Prêt pour développement
```

---

Pour plus d'aide, consultez :
- [SETUP_SEEDERS.md](./SETUP_SEEDERS.md)
- [README_SEEDERS.md](./README_SEEDERS.md)
- [SEEDERS_INDEX.md](./SEEDERS_INDEX.md)
