# 📚 Index - Documentation des Seeders

## Quick Navigation

### 🚀 Je veux juste commencer
→ **[SEEDING_QUICK_START.md](./SEEDING_QUICK_START.md)** (2 minutes)

```bash
python seed.py
```

### 📖 Je veux comprendre le système
→ **[README_SEEDERS.md](./README_SEEDERS.md)** (10 minutes)

### 📋 Je veux connaître tous les détails
→ **[SEEDERS.md](./SEEDERS.md)** (20 minutes)

### 🔧 Je veux intégrer avec FastAPI
→ **[MAIN_PY_INTEGRATION_EXAMPLE.md](./MAIN_PY_INTEGRATION_EXAMPLE.md)** (10 minutes)

### 📊 Je veux voir un résumé
→ **[SEEDERS_SUMMARY.md](./SEEDERS_SUMMARY.md)** (5 minutes)

---

## 📁 Fichiers de code source

### Seeders
```
app/seeders/
├── base_seeder.py              # Classe abstraite pour tous les seeders
├── run_seeders.py              # Orchestrateur (exécute tous les seeders)
├── seeders_config.py           # Configuration centralisée
├── user_seeder.py              # Crée 5 utilisateurs
├── house_seeder.py             # Crée 2 maisons et 5 unités
├── entity_role_seeder.py       # Crée 5 rôles contextuels
├── lease_seeder.py             # Crée 2 bails et 4 signatures
├── payment_seeder.py           # Crée portefeuilles et paiements
├── contribution_seeder.py      # Crée cotisations et nettoyage
├── meter_reading_seeder.py     # Crée relevés et factures
├── communication_seeder.py     # Crée annonces et préférences
├── social_seeder.py            # Crée posts et interactions
└── subscription_seeder.py      # Crée abonnements
```

### Scripts
```
xwheto_Backend/
├── seed.py                     # CLI pour exécuter les seeders
└── verify_seeders.py           # Vérifier la configuration
```

---

## 🗂️ Documentation

| Fichier | Audience | Temps | Sujet |
|---------|----------|-------|--------|
| **SEEDING_QUICK_START.md** | Développeurs pressés | 2 min | TL;DR - juste les commandes |
| **README_SEEDERS.md** | Nouveaux développeurs | 10 min | Guide complet et workflow |
| **SEEDERS.md** | Développeurs détaillés | 20 min | Documentation exhaustive |
| **MAIN_PY_INTEGRATION_EXAMPLE.md** | Intégrateurs | 10 min | Comment intégrer avec FastAPI |
| **SEEDERS_SUMMARY.md** | Gestionnaires | 5 min | Vue d'ensemble exécutive |
| **SEEDERS_INDEX.md** | Tout le monde | 2 min | Ce fichier - navigation |

---

## ⚡ Commandes rapides

### Exécuter les seeders
```bash
python seed.py
```

### Vérifier la configuration
```bash
python verify_seeders.py
```

### Se connecter avec les crédentiales de test
```
Email: alice@example.com
Password: password123
```

---

## 🎯 Checklists par profil

### Nouveau développeur
- [ ] Lire [SEEDING_QUICK_START.md](./SEEDING_QUICK_START.md)
- [ ] Exécuter `python seed.py`
- [ ] Vérifier avec `python verify_seeders.py`
- [ ] Se connecter avec alice@example.com / password123
- [ ] Lire [README_SEEDERS.md](./README_SEEDERS.md) pour plus

### Développeur existant
- [ ] Exécuter `python seed.py` une fois
- [ ] Consulter [SEEDERS.md](./SEEDERS.md) pour les détails
- [ ] Intégrer avec FastAPI si nécessaire

### DevOps / Infrastructure
- [ ] Lire [README_SEEDERS.md](./README_SEEDERS.md) section "Production"
- [ ] Consulter [MAIN_PY_INTEGRATION_EXAMPLE.md](./MAIN_PY_INTEGRATION_EXAMPLE.md)
- [ ] S'assurer que seeders ne s'exécutent PAS en production

### Testeur QA
- [ ] Lire [SEEDERS_SUMMARY.md](./SEEDERS_SUMMARY.md) pour les données disponibles
- [ ] Utiliser les crédentiales de test fournis
- [ ] Consulter [README_SEEDERS.md](./README_SEEDERS.md) pour réinitialiser

---

## 📊 Données disponibles

### Utilisateurs
```
Alice (bailleur)       → alice@example.com / password123
Bob (locataire)        → bob@example.com / password123
Charlie (manager)      → charlie@example.com / password123
Diana (locataire)      → diana@example.com / password123
Eric (bailleur)        → eric@example.com / password123
```

### Immobilier
```
2 Maisons
5 Unités (chambres, boutiques)
2 Bails actifs
2 Règlements intérieurs
```

### Finances
```
2 Portefeuilles (Alice: 550k, Eric: 600k XOF)
4 Paiements de loyers
5 Transactions bancaires
```

Pour la liste complète, voir [SEEDERS_SUMMARY.md](./SEEDERS_SUMMARY.md).

---

## 🚦 Flux de travail typique

```
1. Installation de la base de données
   ↓
2. Exécuter les migrations (alembic)
   ↓
3. Exécuter les seeders (python seed.py)
   ↓
4. Démarrer le serveur (uvicorn)
   ↓
5. Se connecter et tester
```

---

## 🤔 FAQ rapide

**Q: Comment exécuter les seeders ?**
R: `python seed.py`

**Q: Les seeders peuvent-ils s'exécuter plusieurs fois ?**
R: Oui, ils sont idempotents. Les données existantes sont skippées.

**Q: Puis-je modifier les seeders ?**
R: Bien sûr ! Consultez [SEEDERS.md](./SEEDERS.md) section "Développement"

**Q: Comment réinitialiser les données ?**
R: Supprimer les migrations et re-appliquer, puis `python seed.py`

**Q: Les seeders existent-ils en production ?**
R: Non ! Consultez [README_SEEDERS.md](./README_SEEDERS.md) section "Production"

Pour plus de FAQ, voir [README_SEEDERS.md](./README_SEEDERS.md#-dépannage).

---

## ✅ Verification checklist

Avant de commencer, assurez-vous que :
- [ ] Base de données initialisée (`alembic upgrade head`)
- [ ] Migrations appliquées
- [ ] Variables d'environnement configurées
- [ ] Accès à `python seed.py`

Vérifier tout cela :
```bash
python verify_seeders.py
```

---

## 📚 Pour aller plus loin

1. **Ajouter un nouveau seeder** → [SEEDERS.md](./SEEDERS.md) section "Développement"
2. **Intégrer avec FastAPI** → [MAIN_PY_INTEGRATION_EXAMPLE.md](./MAIN_PY_INTEGRATION_EXAMPLE.md)
3. **Customiser les données** → Modifier les fichiers seeders
4. **Automation** → Créer un hook pour auto-seed

---

## 🎓 Structure pédagogique

### Niveau 1 : Débutant
1. [SEEDING_QUICK_START.md](./SEEDING_QUICK_START.md) - Les bases
2. `python seed.py` - Exécution

### Niveau 2 : Intermédiaire
1. [README_SEEDERS.md](./README_SEEDERS.md) - Comprendre le système
2. Modifier un seeder simple
3. Exécuter `verify_seeders.py`

### Niveau 3 : Avancé
1. [SEEDERS.md](./SEEDERS.md) - Doc complète
2. [MAIN_PY_INTEGRATION_EXAMPLE.md](./MAIN_PY_INTEGRATION_EXAMPLE.md) - Intégration
3. Créer un nouveau seeder
4. Configurer l'auto-seed

---

## 🎯 Résumé en une ligne

> Exécutez `python seed.py` et votre base de données sera remplie avec 50+ objets de test réalistes et prêts à l'emploi.

---

**Besoin d'aide ?** Consultez le guide correspondant à votre question ci-dessus ! 🚀
