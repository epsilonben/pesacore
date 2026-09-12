# Architecture des Services API - Frontend

## 🏗️ Vue d'ensemble

Cette architecture centralise la gestion des appels API et élimine les URLs codées en dur dans les composants.

## 📁 Structure des Fichiers

### Configuration
- `config/api.ts` - Configuration centralisée des URLs et endpoints
- `services/api.ts` - Service API principal avec intercepteurs

### Services Spécialisés
- `services/sites.ts` - Gestion des sites et multi-tenancy
- `services/dashboard.ts` - Statistiques du dashboard
- `services/weighing.ts` - Gestion des pesées

## 🔧 Configuration

### Variables d'Environnement
```bash
# .env.local
VITE_API_BASE_URL=https://api.local.ci/api/v1
```

### Configuration Automatique
Le système détecte automatiquement l'environnement :
- **Development** : `https://api.local.ci`
- **Staging** : `https://api.staging.ci`
- **Production** : `https://api.pesacore.app`

## 🚀 Utilisation

### Service API Principal
```tsx
import apiService from '../services/api';

// GET request
const response = await apiService.get('/sites/');
const data = response.data;

// POST request
const result = await apiService.post('/sites/switch/', { site_code: 'SITE1' });
```

### Service Sites
```tsx
import sitesService from '../services/sites';

// Récupérer les sites
const sites = await sitesService.getSites();

// Changer de site
const result = await sitesService.switchSite('SITE1');
```

### Service Dashboard
```tsx
import dashboardService from '../services/dashboard';

// Récupérer toutes les statistiques
const stats = await dashboardService.getDashboardStats();
```

## 🔒 Authentification

### Intercepteurs Automatiques
- Ajout automatique du token Bearer
- Gestion des erreurs 401 avec refresh automatique
- Redirection vers login si nécessaire

### Gestion des Tokens
```tsx
// Définir le token
apiService.setAuthToken(token);

// Vérifier l'authentification
const isAuth = apiService.isAuthenticated();
```

## 📊 Endpoints Disponibles

### Sites et Multi-Tenancy
- `GET /sites/` - Liste des sites
- `GET /sites/tenants/` - Liste des tenants
- `POST /sites/switch/` - Changer de site
- `GET /sites/active/` - Site actif
- `GET /sites/my-sites/` - Sites accessibles

### Authentification
- `POST /auth/token/` - Connexion
- `POST /auth/token/refresh/` - Rafraîchir le token
- `GET /auth/users/` - Liste des utilisateurs

### Pesées
- `GET /weighing/api/pesées/statistiques/` - Statistiques
- `GET /weighing/api/weighing-tickets/` - Tickets de pesée

## 🛠️ Gestion des Erreurs

### Stratégie de Retry
- Maximum 3 tentatives
- Délai de 1 seconde entre les tentatives
- Timeout de 30 secondes par requête

### Gestion des Réponses
```tsx
try {
  const response = await apiService.get('/sites/');
  const data = response.data;
  // Traitement des données
} catch (error) {
  if (error.response?.status === 401) {
    // Gestion de l'erreur d'authentification
  } else if (error.response?.status === 404) {
    // Gestion de l'erreur 404
  }
}
```

## 🔄 Migration

### Avant (URLs codées en dur)
```tsx
const response = await fetch('https://api.local.ci/api/v1/sites/', {
  headers: {
    'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
    'Content-Type': 'application/json',
  },
});
```

### Après (Service centralisé)
```tsx
const sites = await sitesService.getSites();
```

## 📝 Bonnes Pratiques

### ✅ À Faire
- Utiliser les services spécialisés
- Gérer les erreurs avec try/catch
- Utiliser la configuration centralisée
- Tester les endpoints avec les composants de test

### ❌ À Éviter
- URLs codées en dur dans les composants
- Appels fetch directs
- Gestion manuelle des headers d'authentification
- Duplication de la logique API

## 🧪 Tests

### Composants de Test
- `ApiTest` - Test direct des endpoints
- `DashboardTest` - Test avec données simulées
- `TestPage` - Page de test complète

### Utilisation
```tsx
import { TestPage } from './components/administration/TestPage';

// Afficher la page de test
<TestPage />
```

## 🔗 Liens Utiles

- [Configuration API](./config/api.ts)
- [Service API Principal](./api.ts)
- [Service Sites](./sites.ts)
- [Service Dashboard](./dashboard.ts)
- [Guide de Débogage](../components/administration/DEBUG_GUIDE.md)

## 🚀 Déploiement

### Environnements
1. **Development** : Configuration locale
2. **Staging** : Tests et validation
3. **Production** : Environnement final

### Variables d'Environnement
```bash
# Production
VITE_API_BASE_URL=https://api.pesacore.app/api/v1

# Staging
VITE_API_BASE_URL=https://api.staging.ci/api/v1

# Development
VITE_API_BASE_URL=https://api.local.ci/api/v1
```

## 📊 Monitoring

### Logs
- Niveau de log configurable par environnement
- Traçage des appels API
- Gestion des erreurs avec contexte

### Métriques
- Temps de réponse des API
- Taux de succès/échec
- Utilisation des endpoints
