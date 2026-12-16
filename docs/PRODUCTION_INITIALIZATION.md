# Initialisation de production PESACORE

Ce document décrit la procédure d’initialisation système de PESACORE.
Elle prépare les permissions, les rôles et les référentiels globaux.
Elle ne crée ni tenant, ni site, ni compte, ni donnée métier.

Ne jamais exécuter cette procédure contre une base de production depuis un poste non maîtrisé.
Les commandes ci-dessous s’appliquent d’abord sur un environnement de validation.

## Prérequis

- PostgreSQL 16
- migrations Django appliquées jusqu’à la dernière révision validée
- un superadministrateur Django déjà créé, si l’environnement existe déjà
- accès shell au conteneur ou à l’hôte applicatif
- aucune donnée fictive préchargée

Commandes historiques à ne pas utiliser pour la production :

- `bootstrap_admin` : crée un tenant `PESACORE`, un site `ABJ` et un mot de passe par défaut
- `create_default_records` : crée un site, un pont, un camion, un chauffeur, un produit et un fournisseur de démonstration
- fixtures `weighing/fixtures/*.json` et `sitesmgmt/fixtures/initial_*.json` : données de démonstration
- `generate_permissions --reset` / `init_permissions --reset` : suppression automatique désactivée

Le point d’entrée Docker exécute uniquement les migrations. Il n’appelle pas `bootstrap_production`.

## Source réelle des autorisations

L’autorisation runtime combine plusieurs mécanismes :

1. `accounts.User.is_superuser` et `is_staff` ouvrent l’administration SaaS.
2. `accounts.Permission.name` est le code de permission. Le champ historique `code` n’existe pas sur le modèle.
3. `accounts.Role.name` identifie le rôle. `display_name` n’existe pas sur `accounts.Role`; il existe sur `platformmgmt.PlatformRole`.
4. `accounts.RolePermission.access_level` vaut `read`, `write` ou `admin`. Le niveau par défaut d’une permission est `Permission.default_access_level`.
5. `accounts.UserRole` porte les affectations globales.
6. `sitesmgmt.UserSiteAssignment.role` porte les affectations de site.
7. `platformmgmt.TenantUser.role` porte les rôles d’entreprise.
8. Les groupes Django `platform_<role>` sont créés pour chaque `PlatformRole`.
9. Des mappings hardcodés restent actifs dans `core.permissions` pour préserver les parcours déjà en production.

Le superadministrateur existant accède déjà à l’administration SaaS via `is_superuser`.
L’affectation explicite `PLATFORM_SUPER_ADMIN` n’est pas requise pour cet accès actuel.
Elle reste recommandée pour la traçabilité, via une commande séparée.

## Commandes

```bash
python manage.py bootstrap_production --dry-run
python manage.py bootstrap_production --check
python manage.py bootstrap_production --permissions-only
python manage.py bootstrap_production --roles-only
python manage.py bootstrap_production --references-only
python manage.py bootstrap_production
python manage.py assign_platform_admin --username USERNAME --actor ACTOR
python manage.py assign_platform_admin --username USERNAME --dry-run
```

Options de `bootstrap_production` :

- `--dry-run` : simule dans une transaction puis annule toute écriture
- `--permissions-only` : crée uniquement les permissions système manquantes
- `--roles-only` : crée uniquement les rôles standards et les `RolePermission` manquantes des rôles système
- `--references-only` : crée uniquement les référentiels globaux manquants
- `--check` : vérifie l’état sans créer ; code de sortie non nul si incomplet

Les options `--permissions-only`, `--roles-only` et `--references-only` sont exclusives.

## Ordre d’exécution

1. Appliquer les migrations : `python manage.py migrate --noinput`
2. Vérifier : `python manage.py check`
3. Simuler : `python manage.py bootstrap_production --dry-run`
4. Initialiser : `python manage.py bootstrap_production`
5. Contrôler : `python manage.py bootstrap_production --check`
6. Si un accès plateforme traçable est requis : `python manage.py assign_platform_admin --username USERNAME --actor ACTOR`
7. Créer ensuite le premier tenant, le premier site et les affectations utilisateurs via l’API d’administration

Reprise après initialisation partielle :

1. `python manage.py bootstrap_production --permissions-only`
2. `python manage.py bootstrap_production --roles-only`
3. `python manage.py bootstrap_production --references-only`
4. `python manage.py bootstrap_production --check`

La commande est idempotente. Une seconde exécution conserve l’existant.

## Règles de conservation

- aucun rôle n’est supprimé
- un rôle désactivé volontairement n’est pas réactivé
- une permission personnalisée n’est pas écrasée
- une `RolePermission` existante n’est pas recalculée
- un référentiel déjà présent n’est pas remplacé
- les rôles historiques (`ADMINISTRATEUR`, `SUPERVISEUR`, `OPERATEUR`, `AGENT_QUALITE`, etc.) sont conservés
- les permissions standards sont affectées uniquement aux 13 rôles système
- aucun superadministrateur n’est créé
- aucun mot de passe n’est modifié
- aucun email n’est envoyé
- aucune donnée CITA, tenant fictif, site fictif, fournisseur, chauffeur, camion, pont ou pesée n’est créée

## Matrice des rôles

### Plateforme

| Rôle | Niveau | Portée |
|---|---|---|
| `PLATFORM_SUPER_ADMIN` | 0 | droits globaux de plateforme |
| `PLATFORM_ADMIN` | 1 | gestion globale des tenants et de la configuration |
| `PLATFORM_SUPPORT` | 2 | support en lecture |

### Entreprise

| Rôle | Niveau | Portée |
|---|---|---|
| `TENANT_OWNER` | 3 | droits d’entreprise |
| `TENANT_ADMIN` | 4 | administration d’entreprise |
| `TENANT_MANAGER` | 5 | gestion opérationnelle d’entreprise |

### Site

| Rôle | Niveau | Portée |
|---|---|---|
| `SITE_ADMIN` | 6 | administration d’un site |
| `SITE_MANAGER` | 7 | gestion d’un site |
| `SITE_SUPERVISOR` | 8 | supervision des opérations d’un site |

### Opérationnel

| Rôle | Niveau | Portée |
|---|---|---|
| `QUALITY_AGENT` | 9 | qualité et refoulement |
| `STORE_MANAGER` | 9 | stocks et magasins |
| `OPERATOR` | 10 | opérations de pesée, y compris `weighing.complete` |
| `VIEWER` | 11 | consultation |

## Matrice des permissions

Les codes frontend de `frontend/src/types/permissions.ts` sont initialisés.
Les codes backend réellement contrôlés, notamment `weighing.read`, `weighing.update`, `weighing.complete`, `product.read`, `site.update` et `tenant.update`, sont également initialisés.

Correspondances principales :

- `weighing.view` → `weighing.read`
- `weighing.edit` → `weighing.update`
- `weighing.complete` est un code autonome, également relié à `weighing.update` pour les contrôles backend historiques

Droits distinctifs :

- `PLATFORM_SUPER_ADMIN` : tous les codes frontend, plus les codes plateforme backend
- `PLATFORM_ADMIN` : tenants, sites, invitations, audit, statistiques
- `PLATFORM_SUPPORT` : lecture plateforme, sans création de tenant
- `TENANT_OWNER` : sites, utilisateurs du tenant, pesée, qualité, stock, export
- `OPERATOR` : pesée, tickets, refoulement en création, `weighing.complete`
- `VIEWER` : lecture et exports, sans création

Les rôles historiques restent disponibles. Leur correspondance fonctionnelle est :

- `ADMINISTRATEUR` → `TENANT_OWNER`
- `SUPERVISEUR` → `SITE_SUPERVISOR`
- `OPERATEUR` → `OPERATOR`
- `AGENT_QUALITE` → `QUALITY_AGENT`
- `admin_system` → `PLATFORM_ADMIN`

Ces correspondances ne réaffectent pas automatiquement les utilisateurs existants.

## Référentiels initialisés

Créés uniquement s’ils sont absents :

- villes et communes de Côte d’Ivoire (`PbSettings.villes`)
- motifs de refoulement (`PbSettings.motif_refoulee`)
- unités de mesure (`PbSettings.unites_mesure`)
- types de documents (`PbSettings.types_documents`)
- modules applicatifs (`PbSettings.modules_applicatifs`)
- paramètres plateforme : fuseau `Africa/Abidjan`, locale `fr-CI`, version de bootstrap
- modèles de notifications système déjà validés dans `notifications/fixtures/notification_templates.json`

Il n’existe pas de modèle dédié pour les unités, les types de documents ou les modules.
Ces listes sont donc stockées dans `PbSettings`.

## Création du premier tenant

Après `bootstrap_production --check` réussi :

1. Se connecter avec le superadministrateur existant
2. Créer le tenant réel via l’API d’administration plateforme
3. Ne pas charger `sitesmgmt/fixtures/initial_tenant.json`
4. Vérifier que le code tenant n’est pas un code de démonstration

Le bootstrap ne crée aucun tenant.

## Création du premier site

1. Créer le site réel rattaché au tenant
2. Renseigner le fuseau `Africa/Abidjan` si le site est en Côte d’Ivoire
3. Ne pas exécuter `create_default_records`
4. Créer ensuite, manuellement et selon le besoin métier, les ponts, produits et partenaires réels

## Affectation des utilisateurs

1. Créer les comptes nominatifs, sans mot de passe par défaut
2. Affecter un `UserRole` si l’utilisateur a un rôle global ou d’entreprise
3. Affecter un `UserSiteAssignment` pour chaque site autorisé
4. Affecter un `TenantUser` pour les rôles `TENANT_OWNER`, `TENANT_ADMIN` ou `TENANT_MANAGER`
5. Pour un administrateur plateforme non superuser, utiliser un compte `is_staff` puis `assign_platform_admin`

`assign_platform_admin` exige `--username`. Elle refuse un compte inactif, un compte ni staff ni superuser, et ne sélectionne jamais le premier utilisateur de la base.

## Superadministrateur existant

- ne pas recréer le compte
- ne pas changer son mot de passe
- `is_superuser` suffit aujourd’hui pour l’administration SaaS
- `assign_platform_admin --username USERNAME` ajoute `PLATFORM_SUPER_ADMIN`, le groupe Django correspondant et un `PlatformAuditLog`

## Procédure de reprise après échec

1. Lire le rapport de `bootstrap_production`
2. Corriger l’incohérence bloquante sans supprimer de données
3. Relancer `python manage.py bootstrap_production`
4. Contrôler avec `--check`
5. Si une personnalisation a été détectée comme conflit, la conserver : le bootstrap ne l’écrase pas

En cas d’échec pendant `--dry-run`, aucune reprise de données n’est nécessaire : aucune écriture persistante n’a été validée.

## Incompatibilités connues

- `accounts.Role` n’a pas de champ `display_name` ; l’API le dérive du `name`
- `Permission.code` est un alias de sérialisation de `Permission.name`
- `HasPermission` contrôle encore des codes backend (`weighing.read`) distincts des codes frontend (`weighing.view`)
- `PeseeViewSet` reste principalement protégé par `IsAuthenticated` ; l’isolation tenant/site repose sur le contexte et les querysets
- `is_staff` ouvre encore un accès plateforme large, comportement conservé pour ne pas casser la production
- les mappings hardcodés de `core.permissions` restent en place tant que toutes les dépendances historiques n’ont pas été retirées
- le signal `validate_platform_role` refusait auparavant tout niveau supérieur à 2, y compris pour les rôles tenant, site et opérationnels ; il accepte désormais les plages 0-2, 3-5, 6-8 et 9-11
