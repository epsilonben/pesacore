# Audit multi-tenant PESACORE — ouverture commerciale

Date : 16 décembre 2026  
Périmètre : API Django REST, isolation entreprises / sites, authentification JWT, endpoints publics.  
Données : uniquement des jeux fictifs et des bases de test / migration isolées. Aucune donnée de production n’a été lue ni copiée.

## 1. Architecture examinée

| Zone | Constat |
|---|---|
| `core/middleware.py` | `ActiveSiteMiddleware` résout JWT tôt, valide les headers, n’accepte plus un site non affecté. |
| `core/middlewares.py` | `SessionActivityMiddleware` prolonge la session Django en cas d’activité. L’ancien `ActiveSiteMiddleware` 403 n’est plus branché. |
| `core/permissions.py` | Permissions de rôles présentes, mais plusieurs ViewSets métier ne s’appuyaient que sur `IsAuthenticated`. Les staff/superuser bypassent. |
| `accounts` | Sessions utilisateur déjà limitées au compte. Liste utilisateurs désormais bornée aux tenants affectés hors plateforme. |
| `sitesmgmt` | `my-sites` / switch déjà basés sur affectations. Liste / mutation des tenants trop ouvertes avant correction. |
| `administration` | Assignations par `user_id` lisibles par tout compte authentifié avant correction. |
| `platformmgmt` | Plusieurs endpoints de diagnostic / création utilisateur trop ouverts avant correction. |
| `weighing` | `PeseeViewSet` et plusieurs modules contournaient le mixin tenant. Stats / exports maintenant scopés. |
| `pont_bascule` | Queryset et `by_site` validés. Agents de pesage : WS local, hors API métier. |
| `notifications` | Déjà limitées à `request.user`. |
| `settings` | Catalogues authentifiés. |
| `public_site` | Création demande / contact publics ; admin des demandes réservé plateforme. |

Mécanisme retenu :

1. JWT authentifié dans le middleware et dans `TenantJWTAuthentication`.
2. Headers `x-tenant-id`, `x-site-id`, `X-Active-Site` confrontés aux affectations.
3. Header non autorisé : contexte refusé, queryset vide (fail-closed).
4. Sans header : site par défaut de l’utilisateur.
5. Opérateur plateforme sans header : vue globale console.

## 2. Défauts identifiés

### Critiques (corrigés)

- Permission DRF par défaut `AllowAny`.
- JWT invisible au middleware Django : le contexte tenant n’était jamais posé pour l’app.
- Le frontend envoie `x-tenant-id` / `x-site-id` ; l’ancien middleware attendait surtout `X-Active-Site`.
- `TenantScopedMixin` renvoyait tout le queryset si le contexte était vide.
- `PeseeViewSet.get_queryset` ne filtrait pas.
- Stats, stocks, ponts, tickets, fiches, emails, analyses, mouvements, traçabilité : lectures croisées possibles.
- Headers forgés d’un autre tenant pouvaient laisser le contexte vide puis exposer toutes les lignes.
- Debug plateforme, sync-roles, création utilisateur plateforme, test email.
- Liste de tous les tenants et IDOR sur les assignations.
- Refresh JWT sans rejet fiable des comptes inactifs, sans rotation dans la vue custom.
- Throttling déclaré mais classes par défaut absentes ; production écrasait les taux `login` / `public_form`.
- Catalogues clients / remorques / exportateurs / transporteurs / convoyeurs / conditionnements / fiches sans tenant : lecture croisée possible.
- `PermissionManager` des utilisateurs renvoyait toujours vrai : un opérateur pouvait bloquer, supprimer ou réinitialiser un compte.
- Historique de connexion / audit utilisateur lisible par identifiant sans passer par le queryset tenant.

### Élevés (corrigés ou bornés)

- Création de pesée sans tampon tenant/site.
- Exports Excel/PDF/CSV et rapports stock non scopés.
- Écriture des rôles / permissions ouverte à tout compte authentifié.
- `cors-test` public renvoyait les en-têtes de requête.

## 3. Corrections apportées

- Défaut `IsAuthenticated` ; publics explicites : health, login, refresh, 2FA login, demandes d’accès, contact.
- `core/tenant_context.py`, `core/authentication.py`, middleware fail-closed.
- Scoping pesées, tickets, stocks, mouvements, stats, ponts, magasins, campagnes, lots et modules de traçabilité.
- Validation `site_id` query contre les affectations.
- JWT : login/refresh refusent un compte inactif ; refresh tourne et blackliste l’ancien jeton ; logout blackliste.
- Throttling anon/user + login + formulaires publics ; taux production réalignés pour ne pas casser l’UI métier.
- Migration `weighing.0073_backfill_pesee_tenant_site` : tamponne les pesées historiques depuis le pont, sans réécrire d’anciennes migrations.
- Migrations `0074_catalog_tenant_site` et `0075_backfill_catalog_tenant_site` : rattachement tenant/site des catalogues et fiches, backfill depuis les pesées / camions / produits.
- Mutations utilisateurs réservées à la plateforme ou aux rôles `SITE_ADMIN` / `TENANT_ADMIN` / `TENANT_OWNER` / `TENANT_MANAGER` / `ADMINISTRATEUR`.
- Tests d’isolation deux tenants / trois sites / profils opérateur, site distinct, plateforme, compte inactif, catalogues, schéma, IDOR login-history.

Parcours métier conservés : CRUD pesée, tickets, stock, campagnes, lots, ponts, site public, login. Les agents restent sur le WebSocket local.

## 4. JWT, sessions, révocation, limitation

| Contrôle | État |
|---|---|
| Access / refresh par défaut | 1 jour / 7 jours si l’environnement ne surcharge pas |
| Rotation + blacklist | Activées ; refresh custom aligné |
| Logout | Blacklist du refresh |
| Compte inactif | Login 403 ; refresh 403 ; règle simplejwt sur l’access token |
| Sessions Django | Activité 2 h via `SessionActivityMiddleware` |
| Sessions API | Limitées au compte, hors staff |
| Rate limit | anon 60/min, user 180/min en prod, login 10/min, formulaires 10/h |
| Tests | Throttling désactivé dans `core.settings.test` pour éviter les 429 |

Point d’attention environnement : `SIMPLE_JWT_*_LIFETIME` est interprété en **jours**. Un `.env` local avec `60` / `10080` produit donc 60 jours / 10080 jours si ces valeurs sont reprises telles quelles. À aligner avant commercialisation.

## 5. Accès publics vérifiés

- Health OK sans JWT.
- Login / refresh OK sans JWT.
- Contact et demande d’accès OK sans JWT (honeypot inclus).
- Pesées, tenants, debug, schéma : 401 sans JWT.
- Schema/docs/redoc : `IsAuthenticated`. Contrôle runtime avec `Host: localhost` : `/api/schema/` et `/api/docs/` → 401, `/api/health/` → 200.
- Dump des routes : seuls health, cors-test, login/refresh/2FA et formulaires publics restent `AllowAny`.

## 6. Tests automatisés

Fichier : `backend/src/core/tests/test_multitenant_isolation.py`

Couverture :

- 401 sur pesées anonymes
- formulaires publics et health
- login / refresh publics
- login et refresh d’un compte inactif
- isolation pesées tenant A / B
- retrieve croisé → 404
- header site/tenant forgé : pas de fuite B
- isolation de site dans le même tenant
- statistiques scopées
- ponts scopés
- sync-roles 401 anonyme
- debug tenant 403 pour un opérateur
- `my-sites` limité aux affectations
- liste tenants sans organisation étrangère
- assignations d’un utilisateur d’un autre tenant : liste vide
- clients tamponnés isolés entre tenants
- schéma OpenAPI 401 anonyme
- login-history d’un utilisateur d’un autre tenant → 404
- opérateur sans rôle admin : blocage d’un autre compte → 403

Base : PostgreSQL de test Django (`test_pont_bascule`), données fictives.

## 7. Résultats de validation

| Contrôle | Résultat |
|---|---|
| `python manage.py check` | OK, 0 issue |
| `makemigrations --check --dry-run` | Aucun changement manquant |
| Migrations sur PostgreSQL vierge `pesago_migrate_fresh` | Toutes OK, y compris `0073`, `0074`, `0075` |
| `migrate --check` sur cette base | OK |
| `pytest -q` (`DJANGO_SETTINGS_MODULE=core.settings.test`) | **88 passed, 1 skipped** |
| Frontend `type-check` + `build` | OK |
| Website `type-check` + `build` | OK |

Le skip restant est le scénario historique `PermissionIntegrationTestCase` déjà désactivé.

## 8. Points restant à traiter avant commercialisation

1. **Lignes historiques non tamponnées** : catalogues, fiches et pesées encore sans tenant/site restent visibles pour tout utilisateur affecté, afin de ne pas masquer le référentiel déjà en production. Après `0073`/`0075`, revoir les lignes toujours orphelines (sans pont, sans pesée, catalogues jamais utilisés).
2. **Catalogues partagés historiquement** : si une même fiche client / remorque a servi deux entreprises, `0075` la laisse non tamponnée pour préserver les deux parcours. Ces lignes restent un canal de fuite jusqu’à dédoublonnage manuel.
3. **Permissions granulaires** : `PeseeViewSet` reste surtout `IsAuthenticated` (+ `CanModifyWeighing` en update). Brancher `weighing.read/create/...` une fois le mapping rôles fiabilisé.
4. **`is_staff` = opérateur plateforme** : un staff métier trop large voit tous les tenants s’il n’envoie pas de header. Restreindre le bypass aux rôles plateforme explicites.
5. **Fichiers média** : en production `DEBUG=False`, Django ne sert pas `/media/`. Les téléchargements authentifiés de fiches renvoient `fichier.url`. Si un reverse-proxy expose ensuite ces fichiers sans auth, le contrôle tenant est contourné. À fermer (auth, URLs signées, ou stockage privé) avant d’ouvrir les pièces jointes aux clients.
6. **Durées JWT d’environnement** : vérifier `.env.production` ; l’unité actuelle est le jour. Viser access court + refresh 7 jours.
7. **Clé secrète de test** trop courte (warning HMAC). Production : `SECRET_KEY` ≥ 32 octets.
8. **Admin Django** : isolation staff, pas isolation API. Comptes staff production à recenser.
9. **Workflows** : `tenant_id` / `site_id` en UUID alors que Site/Tenant sont des entiers. Harmoniser le modèle.
10. **Rôles globaux** : lecture du catalogue de rôles encore possible pour un opérateur. Acceptable pour l’UI, à réduire si le catalogue devient sensible.
11. **Acceptation d’invitation** : exige déjà un compte connecté ; documenter le parcours commercial (création de compte puis acceptation).
12. **Revue manuelle pré-prod** : un compte client A ne doit voir ni pesée, ni pont, ni stock, ni export du client B, headers forgés inclus.

## 9. Risques résiduels acceptés pour cette itération

- Compatibilité des agents de pesage inchangée (pas d’appel aux API pesée Django).
- Catalogues et lignes non tamponnées : compromis pour ne pas masquer le stock / les référentiels déjà en production.
- Plateforme staff sans header : vue transverse volontaire pour l’exploitation.
- Unicité globale de certains codes catalogues (`code_client`, immatriculation remorque) : deux entreprises ne peuvent pas encore réutiliser le même code.

Ces risques restent bloquants pour une isolation commerciale stricte des catalogues orphelins et des fichiers, pas pour l’isolation des pesées, ponts, stocks rattachés, clients tamponnés et statistiques déjà scopés.
