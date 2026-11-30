# 🌱 Seeders - Commencez ici !

Bienvenue ! Ce fichier vous guide pour démarrer avec les seeders Xwétô.

---

## ⚡ 30 secondes pour démarrer

```bash
cd xwheto_Backend
python seed.py
```

✅ Fait ! Votre base de données est maintenant remplie de 50+ objets de test.

---

## 🔐 Se connecter

```
Email: alice@example.com
Password: password123
```

(Voir aussi bob@, charlie@, diana@, eric@example.com)

---

## 📚 Documentation

| Temps | Document | Contenu |
|------|----------|---------|
| 2 min | [SEEDING_QUICK_START.md](./SEEDING_QUICK_START.md) | TL;DR - juste les commandes |
| 5 min | [SETUP_SEEDERS.md](./SETUP_SEEDERS.md) | Configuration initiale |
| 10 min | [README_SEEDERS.md](./README_SEEDERS.md) | Guide complet |
| 20 min | [SEEDERS.md](./SEEDERS.md) | Documentation détaillée |
| - | [SEEDERS_INDEX.md](./SEEDERS_INDEX.md) | Navigation complète |

---

## ✅ Checklist

Avant de commencer :

- [ ] PostgreSQL en cours d'exécution
- [ ] Base de données créée (`createdb xweto_db`)
- [ ] `.env` configuré avec `DATABASE_URL`
- [ ] Migrations appliquées (`alembic upgrade head`)
- [ ] Dépendances Python installées

Besoin d'aide ? Consultez [SETUP_SEEDERS.md](./SETUP_SEEDERS.md)

---

## 🚀 Démarrage rapide

### Étape 1 : Vérifier la configuration
```bash
python verify_seeders.py
```

### Étape 2 : Exécuter les seeders
```bash
python seed.py
```

### Étape 3 : Démarrer le serveur
```bash
uvicorn app.main:app --reload
```

### Étape 4 : Accéder à l'API
```
http://localhost:8000/docs
```

---

## 📊 Quelles données sont créées ?

✅ **5 utilisateurs** (Alice, Bob, Charlie, Diana, Eric)
✅ **2 maisons** avec 5 unités
✅ **2 bails** actifs
✅ **Paiements** et portefeuilles
✅ **Cotisations** et nettoyage
✅ **Relevés de compteurs**
✅ **Annonces** et notifications
✅ **Posts sociaux**
✅ **Abonnements**

**Total : 50+ objets** prêts à utiliser !

---

## 🤔 Questions fréquentes

**Q: Comment exécuter les seeders ?**
```bash
python seed.py
```

**Q: Puis-je les exécuter plusieurs fois ?**
Oui ! Ils sont idempotents. Les données existantes sont skippées.

**Q: Je veux réinitialiser les données ?**
Supprimer les migrations et re-appliquer, puis `python seed.py`

**Q: Où sont les seeders ?**
Dans `app/seeders/` - 13 fichiers Python

**Q: Comment ajouter mes propres données ?**
Modifier les seeders (voir SEEDERS.md)

**Q: Intégrer avec FastAPI automatiquement ?**
Voir MAIN_PY_INTEGRATION_EXAMPLE.md

---

## 🎯 Votre première session

1. **Exécuter les seeders**
   ```bash
   python seed.py
   ```

2. **Démarrer le serveur**
   ```bash
   uvicorn app.main:app --reload
   ```

3. **Accéder à l'API Swagger**
   ```
   http://localhost:8000/docs
   ```

4. **Se connecter**
   - Email: alice@example.com
   - Password: password123

5. **Tester l'API**
   - Explorer les endpoints
   - Vérifier les données créées
   - Faire des requêtes de test

---

## 🛠️ Besoin d'aide ?

### Problème de configuration ?
→ [SETUP_SEEDERS.md](./SETUP_SEEDERS.md)

### Veux comprendre le système ?
→ [README_SEEDERS.md](./README_SEEDERS.md)

### Besoin d'une doc détaillée ?
→ [SEEDERS.md](./SEEDERS.md)

### Veux naviguer la doc ?
→ [SEEDERS_INDEX.md](./SEEDERS_INDEX.md)

### Problème spécifique ?
→ Consulter les logs de `python seed.py` et [SEEDERS.md](./SEEDERS.md) section Troubleshooting

---

## 📁 Structure des fichiers

```
xwheto_Backend/
├── app/seeders/           ← Tous les seeders (13 fichiers)
├── seed.py                ← Commande CLI principale
├── verify_seeders.py      ← Vérifier la configuration
└── [Documentation...]
    ├── 🌱_SEEDERS_START_HERE.md      ← Vous êtes ici!
    ├── SEEDING_QUICK_START.md        ← Quick start
    ├── SETUP_SEEDERS.md              ← Configuration
    ├── README_SEEDERS.md             ← Guide complet
    ├── SEEDERS.md                    ← Doc détaillée
    ├── SEEDERS_INDEX.md              ← Navigation
    ├── SEEDERS_SUMMARY.md            ← Vue d'ensemble
    ├── MAIN_PY_INTEGRATION_EXAMPLE.md ← FastAPI
    └── SEEDERS_CHANGELOG.md          ← Historique
```

---

## ✨ Caractéristiques principales

- ✅ **Facile** - Une seule commande : `python seed.py`
- ✅ **Complet** - 50+ objets créés automatiquement
- ✅ **Idempotent** - Peut s'exécuter plusieurs fois
- ✅ **Documenté** - 8+ documents de documentation
- ✅ **Configurable** - Tous les seeders sont modifiables
- ✅ **Sûr** - Transactions avec gestion d'erreurs

---

## 🚀 Prochaines étapes

1. **Maintenant**
   - Exécuter `python seed.py`
   - Accéder à l'API Swagger
   - Tester les endpoints

2. **Ensuite**
   - Lire README_SEEDERS.md
   - Explorer les seeders dans app/seeders/
   - Modifier les données selon vos besoins

3. **Plus tard**
   - Créer vos propres seeders
   - Intégrer avec FastAPI
   - Automatiser selon vos besoins

---

## 📞 Support rapide

| Besoin | Document |
|--------|----------|
| Démarrer NOW | `python seed.py` |
| TL;DR | [SEEDING_QUICK_START.md](./SEEDING_QUICK_START.md) |
| Config | [SETUP_SEEDERS.md](./SETUP_SEEDERS.md) |
| Guide | [README_SEEDERS.md](./README_SEEDERS.md) |
| Détails | [SEEDERS.md](./SEEDERS.md) |
| Naviguer | [SEEDERS_INDEX.md](./SEEDERS_INDEX.md) |

---

## 🎓 Prêt ?

```bash
# C'est parti !
python seed.py

# Puis accédez à:
# http://localhost:8000/docs
```

**Bienvenue sur Xwétô ! 🚀**

---

*Créé avec ❤️ par Kiro - 2026-11-07*
