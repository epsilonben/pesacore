# Implémentation Multi-Tenant - Pesacore

## Vue d'ensemble

L'implémentation multi-tenant permet à plusieurs organisations (tenants) d'utiliser la même instance de l'application avec une isolation complète des données. Chaque tenant peut avoir plusieurs sites physiques.

## Architecture

### Backend

#### 1. Modèles Django
- **Tenant** : Organisation/entreprise
- **Site** : Emplacement physique appartenant à un tenant
- **UserSite** : Association utilisateur-site avec rôles

#### 2. Champs Multi-Tenant
Ajout des champs `tenant_id` et `site_id` aux modèles principaux :
- `Pesee` (pesées)
- `Produit` (produits)
- `Camion` (camions)
- `Chauffeur` (chauffeurs)
- `Fournisseur` (fournisseurs)

#### 3. Middleware
- **ActiveSiteMiddleware** : Résout le contexte tenant/site actif
- Récupère les informations depuis :
  - Headers HTTP (`X-Tenant-ID`, `X-Site-ID`)
  - Paramètres de requête (`tenant_id`, `site_id`)
  - Premier tenant/site de l'utilisateur

#### 4. Mixin de Filtrage
- **TenantScopedMixin** : Filtre automatiquement les querysets par tenant/site
- Appliqué aux ViewSets pour l'isolation des données

#### 5. Permissions
- **IsActiveTenantAndSite** : Vérifie l'accès utilisateur au tenant/site actif

### Frontend

#### 1. Contexte React
- **TenantContext** : Gestion de l'état tenant/site actif
- Persistance dans localStorage
- Fonctions de changement de contexte

#### 2. Composants
- **SiteSelector** : Sélecteur de site dans l'interface
- Intégré dans le Layout principal

## Migration

### Base de données
```sql
-- Ajout des champs tenant_id et site_id
ALTER TABLE weighing_pesée ADD COLUMN tenant_id bigint NULL;
ALTER TABLE weighing_pesée ADD COLUMN site_id bigint NULL;
-- ... autres tables

-- Index pour performance
CREATE INDEX idx_pesee_tenant_site ON weighing_pesée(tenant_id, site_id);
-- ... autres index
```

### Fichiers modifiés
- `backend/src/weighing/models.py` : Ajout des champs tenant/site
- `backend/src/core/middleware.py` : Middleware de contexte
- `backend/src/core/settings/base.py` : Configuration middleware
- `backend/src/core/utils/mixins.py` : Mixin de filtrage
- `backend/src/weighing/views.py` : Application du mixin aux ViewSets

## Utilisation

### Backend
```python
# Les ViewSets filtrent automatiquement par tenant/site
class PeseeViewSet(TenantScopedMixin, viewsets.ModelViewSet):
    # Filtrage automatique appliqué
    pass
```

### Frontend
```typescript
// Utilisation du contexte tenant
const { activeTenant, activeSite, setActiveSite } = useTenant();

// Changement de site
setActiveSite(newSite);
```

## Sécurité

1. **Isolation des données** : Chaque tenant ne voit que ses données
2. **Validation d'accès** : Vérification des permissions utilisateur
3. **Contexte sécurisé** : Middleware valide l'accès tenant/site

## Tests

L'implémentation a été testée avec succès :
- ✅ Création de tenants et sites
- ✅ Association utilisateur-site
- ✅ Middleware de contexte
- ✅ Création d'objets avec contexte
- ✅ Filtrage par tenant/site
- ✅ Nettoyage des données

## Prochaines étapes

1. **API Frontend** : Intégration avec les services API
2. **Gestion des utilisateurs** : Interface d'administration des tenants/sites
3. **Migration des données** : Attribution des données existantes aux tenants
4. **Monitoring** : Logs et métriques multi-tenant
5. **Tests d'intégration** : Tests end-to-end avec plusieurs tenants

## Notes techniques

- Les champs tenant/site sont `null=True` pour la compatibilité avec les données existantes
- Les index sont créés pour optimiser les performances
- Le middleware est placé après l'authentification pour avoir accès à l'utilisateur
- Le contexte est propagé via les headers HTTP pour le frontend
