# Matrice des permissions PESACORE

Générée après durcissement multi-tenant. La permission par défaut DRF est `IsAuthenticated`.
Les en-têtes `x-tenant-id` / `x-site-id` (et `X-Active-Site`) sont validés contre `UserSiteAssignment`.

Légende isolation :

- **Public** : accessible sans JWT
- **Auth** : JWT / session requis
- **Tenant** : queryset filtré par organisation affectée
- **Site** : queryset filtré par site actif / affectations
- **Plateforme** : `is_staff` / `is_superuser` ou rôles plateforme
- **N/A** : pas de données métier multi-tenant

Les agents de pesage restent sur WebSocket local (`ws://127.0.0.1`) ; ils n’appellent pas ces endpoints Django.

## Endpoints publics nécessaires

| Endpoint | Auth | Rôle | Tenant | Site | Notes |
|---|---|---|---|---|---|
| `GET /health/`, `GET /api/health/` | Public | — | N/A | N/A | Monitoring |
| `POST /api/v1/auth/login/` | Public + throttle `login` | — | N/A | N/A | Compte inactif → 403 |
| `POST /api/v1/auth/token/refresh/` | Public + throttle `login` | — | N/A | N/A | Compte inactif rejeté ; rotation + blacklist |
| `POST /api/v1/auth/verify-two-factor/` | Public + throttle | — | N/A | N/A | 2FA |
| `POST /api/v1/auth/resend-verification-code/` | Public + throttle | — | N/A | N/A | 2FA |
| `POST /api/v1/public/access-requests/` | Public + throttle `public_form` | — | N/A | N/A | Demandes site vitrine |
| `POST /api/v1/public/contact/` | Public + throttle `public_form` | — | N/A | N/A | Contact commercial |
| `GET /api/cors-test/` | Public seulement si `DEBUG` | — | N/A | N/A | 404 en production |

## Authentification et session

| Endpoint | Auth | Rôle | Tenant | Site |
|---|---|---|---|---|
| `POST /api/v1/auth/logout/` | Auth | Utilisateur | N/A | N/A |
| `GET /api/v1/auth/user-profile/` | Auth | Utilisateur | Sites affectés uniquement | Sites affectés |
| 2FA setup/verify/disable/status | Auth | Utilisateur | N/A | N/A |
| `/api/v1/user-sessions/sessions/` | Auth | Utilisateur | Sessions du compte | N/A |

## Sites et tenants

| Endpoint | Auth | Rôle | Tenant | Site |
|---|---|---|---|---|
| `GET /api/v1/sites/my-sites/` | Auth | Utilisateur | Affectations | Affectations |
| `GET /api/v1/sites/active/` | Auth | Utilisateur | Contexte validé | Contexte validé |
| `POST /api/v1/sites/switch/` | Auth | Utilisateur | Site cible affecté | Site cible affecté |
| `POST /api/v1/sites/set-default/` | Auth | Utilisateur | Site affecté | Site affecté |
| `GET /api/v1/sites/statistics/` | Auth | Utilisateur | Site actif validé | Site actif validé |
| `GET /api/v1/sites/`, `/{id}/`, `/create/` | Auth | Staff (`IsAdminUser`) | Plateforme | Plateforme |
| `GET /api/v1/sites/tenants/` | Auth | Utilisateur | Tenants affectés ; staff voit tout | N/A |
| Create/update/delete/block tenant | Auth | Plateforme | Plateforme | N/A |
| Block/unblock site | Auth | `site.update` | Site concerné | Site concerné |

## Pesée, stocks, ponts, traçabilité

Tous ces groupes exigent l’authentification. Un header tenant/site non affecté est refusé (`tenant_context_denied`) et le queryset est vide.

| Groupe | Auth | Rôle | Tenant | Site | Isolation |
|---|---|---|---|---|---|
| `/api/v1/weighing/api/pesees/` + actions | Auth | Opérateur+ ; update via `CanModifyWeighing` | Oui | Oui | `scope_queryset` |
| tickets, emails, analyses qualité, refoulements | Auth | Auth | Via pesée liée | Via pesée liée | Fail-closed |
| fiches | Auth | Auth | Oui, plus pesée liée | Oui | `TenantScopedMixin` ; fiches non liées au tenant actif restent visibles si non tamponnées |
| weighing-tickets | Auth | Auth | Via site du ticket | Oui | `TenantScopedMixin` |
| camions, chauffeurs, produits, fournisseurs | Auth | Auth | Oui | Oui | Catalogues ; lignes non tamponnées encore visibles |
| remorques, clients, exportateurs, transporteurs, convoyeurs, conditionnements | Auth | Auth | Oui | Oui | `TenantScopedMixin` ; backfill `0075` ; lignes non tamponnées encore visibles |
| magasins | Auth | Auth | Via `magasin.site` | Oui ; `site_id` revalidé | Oui |
| stocks, mouvements, rapports, pesées complètes | Auth | Auth | Magasin / pesée | Oui | Oui |
| statistics + export Excel/PDF/CSV | Auth | Auth | Pesées scoped | Pesées scoped | Oui |
| campagnes | Auth | Auth | Tenant actif / affecté | Site ou tous sites | Fail-closed |
| lots, parcours, stocks lot, transferts, ventes, tarifs, factures, dashboard | Auth | Auth | Tenant actif | Site actif sauf `scope=all` | Fail-closed |
| workflows / analyses / steps / pending | Auth | Auth | `tenant_id`/`site_id` UUID comparés en chaîne | Oui | Historique sans IDs conservé |
| autocomplete | Auth | Auth | Tenant + valeurs globales | Site + valeurs globales | Oui |
| `/api/v1/pont-bascule/ponts-bascule/` | Auth | Auth | Oui | Oui ; `site_id` revalidé | Oui |

## Administration, utilisateurs, permissions

| Endpoint | Auth | Rôle | Tenant | Site |
|---|---|---|---|---|
| `/api/v1/users/` lecture | Auth | Utilisateur du tenant | Utilisateurs des tenants affectés | Affectations |
| `/api/v1/users/` création / modification / blocage / reset | Auth | Plateforme ou rôle admin tenant/site | Tenant de la cible | Affectations |
| `/api/v1/users/{id}/login-history/` et `audit-logs/` | Auth | Via queryset tenant | 404 hors tenant | — |
| `/api/v1/admin/users/` | Auth | Liste filtrée hors plateforme | Utilisateurs des tenants affectés | Affectations |
| `/api/v1/admin/users/{id}/assignments/` | Auth | Soi-même, SITE_ADMIN du même tenant, ou plateforme | Oui | Site de l’assignation pour écriture |
| audit logs / sessions site d’un utilisateur | Auth | Même règle de lecture | Oui | — |
| `/api/v1/admin/sessions/` | Auth | Hors staff : sessions du compte | — | — |
| welcome email, reset password admin, bulk sessions | Auth | `IsAdminUser` | Plateforme | — |
| permissions / rôles lecture | Auth | Auth | Catalogue global des rôles | N/A |
| permissions / rôles écriture | Auth | `IsAdminUser` | Plateforme | N/A |
| user-roles lecture | Auth | Hors plateforme : ses rôles | — | — |

## Plateforme et site public admin

| Endpoint | Auth | Rôle | Tenant | Site |
|---|---|---|---|---|
| `/api/v1/platform/tenants/` et actions | Auth | `CanManageTenant` / super admin pour delete | Plateforme | — |
| invitations | Auth | `CanManageTenant` ; accept = utilisateur connecté | Invitation | Site invité |
| `/api/v1/platform/users/`, create/smart/update/password | Auth | `IsPlatformAdmin` | Plateforme | — |
| `/api/v1/platform/sync-roles/` | Auth | Opérateur plateforme | Plateforme | — |
| debug tenant users | Staff via vue Django | Staff | Plateforme | — |
| test-email, health plateforme | Auth | `IsPlatformAdmin` | Plateforme | — |
| `/api/v1/public/admin/access-requests/` | Auth | `IsPlatformAdmin` | Plateforme | — |
| `/api/schema/`, `/api/docs/`, `/api/redoc/` | Auth | Utilisateur connecté | N/A | N/A | Anonyme → 401 |

## Settings

| Endpoint | Auth | Rôle | Tenant | Site |
|---|---|---|---|---|
| `/api/v1/settings/` | Auth | Auth | Paramètres globaux plateforme | N/A |
| `/api/v1/villes-ci/`, `/api/v1/settings/villes-ci/` | Auth | Auth | Référentiel villes | N/A |

Le site vitrine n’appelle pas les villes : le référentiel reste authentifié.

## Notifications

| Endpoint | Auth | Rôle | Tenant | Site |
|---|---|---|---|---|
| notifications / préférences | Auth | Auth | Notifications du compte | N/A |
| templates | Auth | Auth | Templates actifs globaux | N/A |

## Django admin

`/admin/` reste protégé par le staff Django. Ce n’est pas un canal commercial multi-tenant ; les querysets admin ne sont pas le mécanisme d’isolation de l’API métier.

La liste exhaustive des routes (chemin, vue, `permission_classes`) peut être régénérée avec :

```bash
python manage.py dump_permission_matrix
```
