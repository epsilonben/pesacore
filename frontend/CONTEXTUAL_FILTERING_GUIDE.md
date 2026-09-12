# 🔍 Guide du Filtrage Contextuel Multi-Tenant

## 📋 Vue d'ensemble

Le système de filtrage contextuel permet d'appliquer automatiquement des filtres selon le niveau de l'utilisateur et son contexte (tenant/site).

## 🏗️ Architecture

### Niveaux d'utilisateur

1. **🔧 PLATFORM** - Super Admin, Admin, Support
   - Accès à **toutes** les données
   - Pas de filtrage appliqué

2. **🏢 TENANT** - Tenant Owner, Admin, Manager
   - Accès aux données de **son tenant uniquement**
   - Peut gérer plusieurs sites du tenant

3. **🏭 SITE** - Site Admin, Manager, Supervisor
   - Accès aux données de **son site uniquement**
   - Limité à un site spécifique

4. **⚙️ OPERATIONAL** - Operator, Quality Agent, Store Manager, Viewer
   - Accès aux données de **son site assigné uniquement**
   - Rôle opérationnel sur un site spécifique

## 🚀 Utilisation

### 1. Hook de base

```typescript
import { useContextualData } from '@/hooks/useContextualData';

function MyComponent() {
  const { data, loading, error, context } = useContextualData('/api/weighings/');
  
  return (
    <div>
      <p>Contexte: {context.level}</p>
      <p>Données: {data?.count} éléments</p>
    </div>
  );
}
```

### 2. Données paginées

```typescript
import { useContextualPaginatedData } from '@/hooks/useContextualData';

function WeighingsList() {
  const { data, loading, error } = useContextualPaginatedData(
    '/api/weighings/', 
    1, // page
    20, // pageSize
    { status: 'completed' } // paramètres additionnels
  );
  
  return (
    <div>
      {data?.results.map(weighing => (
        <div key={weighing.id}>{weighing.id}</div>
      ))}
    </div>
  );
}
```

### 3. Hooks spécialisés

```typescript
import { 
  useContextualWeighings,
  useContextualStock,
  useContextualUsers 
} from '@/hooks/useContextualData';

function Dashboard() {
  const { data: weighings } = useContextualWeighings();
  const { data: stock } = useContextualStock();
  const { data: users } = useContextualUsers();
  
  // Les données sont automatiquement filtrées selon le contexte
}
```

### 4. Service API direct

```typescript
import contextualApiService from '@/services/contextualApiService';

async function fetchData() {
  // Le filtrage contextuel est appliqué automatiquement
  const weighings = await contextualApiService.getWeighings();
  const stock = await contextualApiService.getStock();
  const users = await contextualApiService.getUsers();
}
```

## 🔧 Configuration Backend

### Headers automatiques

Le système envoie automatiquement ces headers :

```http
x-tenant-id: tenant-123
x-tenant-code: ACME_CORP
x-site-id: site-456
x-site-code: WAREHOUSE_01
```

### Paramètres de requête

```http
GET /api/weighings/?tenant_id=tenant-123&site_id=site-456
```

## 📊 Exemples de filtrage

### Utilisateur PLATFORM
```json
{
  "level": "PLATFORM",
  "canAccessAllTenants": true,
  "canAccessAllSites": true,
  "filters": {}
}
```
→ Voit **toutes** les données

### Utilisateur TENANT
```json
{
  "level": "TENANT",
  "tenantId": "tenant-123",
  "tenantCode": "ACME_CORP",
  "canAccessAllTenants": false,
  "canAccessAllSites": true,
  "filters": {
    "tenant_id": "tenant-123"
  }
}
```
→ Voit uniquement les données du tenant ACME_CORP

### Utilisateur SITE
```json
{
  "level": "SITE",
  "tenantId": "tenant-123",
  "siteId": "site-456",
  "canAccessAllTenants": false,
  "canAccessAllSites": false,
  "filters": {
    "tenant_id": "tenant-123",
    "site_id": "site-456"
  }
}
```
→ Voit uniquement les données du site WAREHOUSE_01

### Utilisateur OPERATIONAL
```json
{
  "level": "OPERATIONAL",
  "tenantId": "tenant-123",
  "siteId": "site-456",
  "canAccessAllTenants": false,
  "canAccessAllSites": false,
  "filters": {
    "tenant_id": "tenant-123",
    "site_id": "site-456"
  }
}
```
→ Voit uniquement les données du site assigné

## 🛠️ Utilitaires

### Vérification d'accès

```typescript
import { canAccessTenant, canAccessSite } from '@/utils/contextFiltering';

// Vérifier l'accès à un tenant
if (canAccessTenant('tenant-123')) {
  // L'utilisateur peut accéder à ce tenant
}

// Vérifier l'accès à un site
if (canAccessSite('site-456', 'tenant-123')) {
  // L'utilisateur peut accéder à ce site
}
```

### Filtrage de listes

```typescript
import { filterByContext } from '@/utils/contextFiltering';

const allWeighings = [...]; // Toutes les pesées
const filteredWeighings = filterByContext(allWeighings);
// Retourne uniquement les pesées accessibles selon le contexte
```

## 🔄 Mise à jour du contexte

Le contexte est automatiquement mis à jour quand :
- L'utilisateur change de tenant/site
- Les permissions changent
- La page est rechargée

## ⚠️ Points d'attention

1. **Sécurité** : Le filtrage frontend est une commodité, la sécurité doit être implémentée côté backend
2. **Performance** : Les requêtes sont automatiquement filtrées, pas besoin de filtrer côté client
3. **Cohérence** : Utilisez toujours les hooks contextuels pour la cohérence
4. **Debug** : Vérifiez les logs de la console pour voir les paramètres de filtrage appliqués

## 🧪 Test

Utilisez le composant `ContextualDataExample` pour tester le filtrage :

```typescript
import ContextualDataExample from '@/components/ContextualDataExample';

function TestPage() {
  return <ContextualDataExample />;
}
```
