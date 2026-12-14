# PESACORE — Traçabilité Lots

## Vue d’ensemble

Évolution progressive autour de l’entité **Lot** sans casser la pesée simple.

| Lot | Contenu |
|-----|---------|
| 2 | Lot, codification, parcours multi-étapes, FK Pesee, documents |
| 3 | StockLotMagasin, mise en magasin / répartition |
| 4 | Transferts magasin |
| 5 | Dossiers vente/export, tarifs, facture, sorties |
| 6 | Dashboard pilotage, tests, cette doc |

## Décisions

1. **Hybride** : sur Nouvelle pesée, sélection optionnelle d’un lot ; sinon auto-création.
2. **Double stock** : `Stock` produit×magasin conservé + `StockLotMagasin` lot×magasin.
3. **Pesée simple** inchangée pour l’opérateur ; parcours multi-étapes = module séparé.

## API (préfixe `/weighing/api/`)

- `lots/` — CRUD, `searchable/`, `mise-en-magasin/`, `start-path/`
- `weighing-paths/` — CRUD parcours, `add-version/`, `versions/<id>/publish/`
- `lot-path-runs/` — lecture + `steps/<id>/complete/`
- `stocks-lot/` — stock par lot, `summary/`
- `transferts-magasin/` — cycle `valider` → `expedier` → `receptionner` / `annuler`
- `dossiers-vente/` — `add-line`, `valider`, `confirmer`, `annuler`, étapes export
- `tarifs/`, `factures/`, `code-sequences/`, `traceability-documents/`
- `traceability-dashboard/` — KPIs pilotage

## Migration

```bash
cd backend
docker compose exec web python manage.py migrate weighing
```

La migration `0069_lots_traceability` crée les tables et **backfill** un Lot par pesée sans lot (réutilise `numero_lot` si présent).

### Erreur `pg_type_typname_nsp_index` / `weighing_codesequenceconfig already exists`

Première exécution interrompue : PostgreSQL a gardé un **type composite** sans table valide. Django refait alors `CREATE TABLE` et échoue.

1. Vérifier l’état : `showmigrations weighing` — si `0069` est déjà `[X]`, **rien à faire** (schéma OK).
2. Si `0069` est `[ ]` et `migrate` échoue avec cette erreur :

```bash
docker compose exec web python manage.py repair_lots_migration
docker compose exec web python manage.py migrate weighing
```

Ne pas utiliser `--force` sauf réinstallation complète de la traçabilité (supprime les tables lot/commerce).

## Codification

`CodeSequenceConfig` par tenant (override site optionnel). Tokens : `{PREFIX}`, `{YYYY}`, `{YY}`, `{MM}`, `{DD}`, `{SEQ:4}`. Allocation via `select_for_update`.

## Parcours multi-étapes

1. Liste : `/administration/parcours` — création/édition : `/administration/parcours/nouveau` ou `/:id`
2. Chaque étape peut définir des **champs dynamiques** (`WeighingPathStepFieldDef`) :
   TEXT, NUMBER, TEXTAREA, DATE, BOOLEAN, SELECT, REFERENCE (produit, magasin, client…)
3. Comportement `PESEE` / `PESEE_VALIDATION` : le frontend injecte automatiquement `WeightCapture`
4. Publier la version → démarrer un run sur un lot → compléter (`field_values`, `poids_kg`)
5. Statut lot → `ELIGIBLE_MAGASIN` puis mise en magasin

Ne pas étendre le legacy `WeighingWorkflow` / `WeighingStep`.

## Permissions cibles

Brancher progressivement `HasPermission` :

- `lot.read` / `lot.create` / `lot.update`
- `path.admin`
- `stock.lot` / `transfer.*` / `sales.*`

En V1, les ViewSets exigent `IsAuthenticated` (comme une partie du stock existant).

## Non-régression pesée simple

- Création pesée sans `lot_id` → lot auto
- Mise en stock existante (`pesees-completes/mettre-en-stock`) conserve le comportement et renseigne `MouvementStock.lot` si présent
- Tests : `weighing/tests/test_lots_traceability.py`
