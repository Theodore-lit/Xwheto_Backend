# Quick Start - Seeding

## TL;DR

```bash
# Exécuter tous les seeders
python seed.py
```

Voilà ! 🎉

## Qu'est-ce qui a été créé ?

✅ **5 utilisateurs** (Alice, Bob, Charlie, Diana, Eric)
✅ **2 maisons** avec 5 unités
✅ **2 bails actifs** (Bob et Diana)
✅ **Paiements et portefeuilles** (Alice et Eric)
✅ **Cotisations collectives** et tours de nettoyage
✅ **Relevés de compteurs et factures**
✅ **Annonces et notifications**
✅ **Posts sociaux** et commentaires
✅ **Abonnements**

## Crédentiales de test

```
Email : alice@example.com
Password : password123

Email : bob@example.com
Password : password123

Email : charlie@example.com
Password : password123

...et plus
```

## Dépannage

**Q: Je reçois "Les utilisateurs existent déjà"**
R: C'est normal, les seeders ne créent les données qu'une seule fois.

**Q: Je veux réinitialiser la base de données**
R: Supprimez les migrations Alembic et réappliquez-les, ou utilisez :
```python
from app.core.database import engine, Base
# Supprimer toutes les tables
await engine.run_sync(Base.metadata.drop_all)
# Recréer les tables
await engine.run_sync(Base.metadata.create_all)
```

## Plus de détails

Consultez [SEEDERS.md](./SEEDERS.md) pour la documentation complète.
