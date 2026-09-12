# Module Multi-Site Multi-Tenant

Ce module implémente la gestion multi-site et multi-tenant pour la plateforme Pesacore, respectant les exigences R16 et R17.

## Architecture

### Modèles

- **Tenant** : Organisation ou entreprise propriétaire des sites
- **Site** : Site physique avec ses paramètres spécifiques
- **UserSite** : Relation utilisateur-site avec rôles et permissions
- **SiteSwitchLog** : Audit des changements de site

### Middleware

- **ActiveSiteMiddleware** : Résout le contexte de site actif via le header `X-Active-Site`
- **SiteSwitchLoggingMiddleware** : Log les changements de site pour audit

### Permissions

- **HasSiteContext** : Vérifie que le contexte de site est disponible (R16)
- **CanSwitchSite** : Vérifie que l'utilisateur peut basculer entre sites
- **IsSiteAdmin** : Vérifie les droits d'administration sur le site actif

## Endpoints API

### Sites accessibles
```
GET /api/v1/sites/my-sites/
```
Retourne la liste des sites accessibles à l'utilisateur connecté.

### Site actif
```
GET /api/v1/sites/active/
```
Retourne le site actif (nécessite le header `X-Active-Site`).

### Changement de site (UC11)
```
POST /api/v1/sites/switch/
Body: { "site_code": "SITE_CODE" }
```
Permet de basculer vers un autre site accessible.

### Création de site (UC12)
```
POST /api/v1/sites/create/
Body: {
  "name": "Nom du site",
  "code": "CODE",
  "site_type": "STANDARD",
  "timezone": "Africa/Abidjan",
  "tenant_code": "PESACORE"
}
```
Création d'un nouveau site (admin uniquement).

### Définir site par défaut
```
POST /api/v1/sites/set-default/
Body: { "site_code": "SITE_CODE" }
```
Définit un site comme site par défaut pour l'utilisateur.

### Statistiques du site
```
GET /api/v1/sites/statistics/
```
Retourne les statistiques du site actif.

## Utilisation Frontend

### Initialisation
```typescript
import sitesService from '../services/sites';

// Après la connexion
await sitesService.initialize();
```

### Changement de site
```typescript
// Basculer vers un autre site
await sitesService.switchSite('SITE_CODE');

// Le header X-Active-Site est automatiquement mis à jour
```

### Composants disponibles
- **SiteSelector** : Sélecteur de site avec support multi-tenant
- **SiteCreationModal** : Modal de création de site (UC12)

## Headers requis

### X-Active-Site
Chaque requête API (sauf auth) doit inclure le header :
```
X-Active-Site: SITE_CODE
```

### Exemples
```bash
# Récupérer les pesées du site ABJ
curl -H "X-Active-Site: ABJ" \
     -H "Authorization: Bearer TOKEN" \
     https://api.example.com/api/v1/weighing/

# Basculer vers le site BOU
curl -X POST \
     -H "X-Active-Site: ABJ" \
     -H "Authorization: Bearer TOKEN" \
     -d '{"site_code": "BOU"}' \
     https://api.example.com/api/v1/sites/switch/
```

## Gestion des erreurs

### Codes d'erreur
- `NO_ACTIVE_SITE` : Aucun site actif trouvé (403)
- `SITE_NOT_FOUND` : Site introuvable (404)
- `ACCESS_DENIED` : Accès refusé au site (403)
- `SITE_CODE_EXISTS` : Code de site déjà utilisé (400)
- `TENANT_NOT_FOUND` : Tenant introuvable (400)

### Cas d'usage UC11

#### Un seul site
- Message informatif : "Vous n'avez accès qu'à un seul site"
- Pas de possibilité de basculement

#### Site inactif
- Erreur 409 ou 503 selon le contexte
- Message : "Site temporairement indisponible"

#### Non autorisé
- Erreur 403 : "Vous n'avez pas accès à ce site"

#### Annulation
- Gérée côté UI avec confirmation utilisateur

## Synchronisation différée (R17)

### Champs ajoutés
Les entités de pesée incluent maintenant :
- `source` : `LOCAL_AGENT` ou `SAAS`
- `sync_status` : `PENDING`, `SENT`, `FAILED`

### Idempotence
Unique constraint sur `(site, ticket_ref, timestamp)` pour éviter les doublons.

### Service de synchronisation
```typescript
// Synchroniser avec l'agent local
await sitesService.syncWithLocalAgent();
```

## Tests

### Exécution
```bash
# Tests unitaires
python manage.py test sitesmgmt.tests.test_multisite

# Tests avec pytest
pytest src/sitesmgmt/tests/test_multisite.py -v
```

### Couverture
- Endpoints `/my-sites`, `/switch`, `/create`, `/active`
- Middleware et résolution du site actif
- Permissions et autorisations
- Cas d'erreur et validation

## Migration et déploiement

### 1. Appliquer les migrations
```bash
python manage.py migrate sitesmgmt
```

### 2. Charger les données initiales
```bash
python manage.py loaddata sitesmgmt/fixtures/initial_tenant.json
```

### 3. Configurer le middleware
Ajouter dans `settings.py` :
```python
MIDDLEWARE = [
    # ... autres middlewares
    'core.middlewares.ActiveSiteMiddleware',
    'core.middlewares.SiteSwitchLoggingMiddleware',
]
```

### 4. Vérifier les permissions
Tous les endpoints métier doivent utiliser `HasSiteContext` :
```python
from sitesmgmt.permissions import HasSiteContext

class WeighingView(generics.ListAPIView):
    permission_classes = [HasSiteContext]
    # ...
```

## Monitoring et logs

### Logs de changement de site
Chaque basculement est loggé avec :
- Utilisateur
- Site de départ et d'arrivée
- Timestamp
- Adresse IP
- User Agent

### Métriques disponibles
- Nombre de sites par tenant
- Utilisateurs par site
- Fréquence des changements de site
- Temps de résolution du contexte

## Sécurité

### Isolation des données
- Chaque site ne voit que ses propres données
- Filtrage automatique via `SiteScopedQuerySetMixin`
- Vérification des permissions à chaque requête

### Audit
- Logs de tous les changements de site
- Traçabilité des actions utilisateur
- Historique des permissions

## Support et maintenance

### Débogage
```python
# Vérifier le site actif
print(request.active_site.code)
print(request.active_tenant.name)

# Vérifier les permissions
from sitesmgmt.permissions import HasSiteContext
permission = HasSiteContext()
print(permission.has_permission(request, None))
```

### Logs
```bash
# Logs de debug
tail -f logs/django.log | grep "Active site resolved"

# Logs de changement de site
tail -f logs/django.log | grep "SiteSwitchLog"
```

## Évolutions futures

- Support des sites temporaires
- Synchronisation en temps réel
- Gestion des fuseaux horaires multiples
- API de gestion des tenants
- Intégration avec des systèmes externes
