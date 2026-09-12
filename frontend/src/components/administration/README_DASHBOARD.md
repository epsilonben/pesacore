# Dashboard Multi-Site - Gestion des Statistiques

Ce composant affiche un dashboard complet avec des cartes de statistiques pour la gestion multi-site et multi-tenant.

## Composants

### DashboardStats
Affiche les statistiques principales du système dans des cartes visuelles :

- **Total Tenants** : Nombre d'organisations actives
- **Total Sites** : Nombre de sites opérationnels  
- **Utilisateurs Actifs** : Nombre d'utilisateurs connectés
- **Sites Bloqués** : Nombre de sites suspendus
- **Total Pesées** : Nombre total de pesées (site actuel)
- **Pesées en Attente** : Pesées en cours de traitement

## Fonctionnalités

### 🔄 Rafraîchissement automatique
- Les statistiques se chargent automatiquement au montage du composant
- Bouton de rafraîchissement manuel disponible
- Gestion des états de chargement avec skeleton loading

### 📊 Données en temps réel
- Récupération des données depuis l'API backend
- Mise à jour automatique lors du changement de site
- Gestion des erreurs avec possibilité de réessayer

### 🎨 Interface utilisateur
- Design responsive avec grille adaptative
- Cartes avec icônes colorées et descriptions
- Animations de hover et transitions fluides
- Gestion des états d'erreur avec messages informatifs

## Utilisation

### Import du composant
```tsx
import DashboardStats from './components/administration/DashboardStats';
```

### Utilisation dans MultiSiteManagement
```tsx
<DashboardStats currentSite={currentSite} />
```

### Props
- `currentSite` : Site actuellement sélectionné (optionnel)

## Service Backend

### DashboardService
Service dédié pour la récupération des statistiques :

```tsx
import dashboardService from '../../services/dashboard';

// Récupérer toutes les statistiques
const stats = await dashboardService.getDashboardStats();

// Récupérer les statistiques d'un site spécifique
const siteStats = await dashboardService.getSiteStatistics('SITE_CODE');
```

### Endpoints API utilisés
- `GET /api/v1/sites/tenants/` - Liste des tenants
- `GET /api/v1/sites/` - Liste des sites
- `GET /api/v1/auth/users/` - Liste des utilisateurs
- `GET /api/v1/weighing/api/pesées/statistiques/` - Statistiques des pesées
- `GET /api/v1/sites/statistics/` - Statistiques d'un site spécifique

## Architecture

### Structure des données
```tsx
interface DashboardStats {
  totalTenants: number;
  totalSites: number;
  activeUsers: number;
  blockedSites: number;
  totalWeighings: number;
  pendingWeighings: number;
}
```

### Gestion d'état
- `stats` : Données des statistiques
- `loading` : État de chargement
- `error` : Gestion des erreurs

### Cycle de vie
1. **Montage** : Chargement automatique des statistiques
2. **Mise à jour** : Rafraîchissement lors du changement de site
3. **Gestion d'erreur** : Affichage des messages d'erreur avec possibilité de réessayer

## Personnalisation

### Couleurs des cartes
Les couleurs sont définies dans le composant et peuvent être modifiées :

```tsx
const statCards = [
  {
    title: 'Total Tenants',
    bgColor: 'bg-blue-100',
    textColor: 'text-blue-600',
    // ...
  }
];
```

### Ajout de nouvelles statistiques
Pour ajouter une nouvelle statistique :

1. Étendre l'interface `DashboardStats`
2. Ajouter la logique de récupération dans `DashboardService`
3. Créer une nouvelle carte dans le composant

## Tests

### Scénarios de test
- Chargement initial des statistiques
- Rafraîchissement manuel
- Gestion des erreurs réseau
- Changement de site actif
- Responsive design sur différentes tailles d'écran

### Données de test
Utiliser les fixtures du backend pour tester avec des données réalistes :
- `backend/src/sitesmgmt/fixtures/`
- `backend/src/weighing/fixtures/`

## Dépendances

### Frontend
- React 18+
- TypeScript
- Tailwind CSS
- Lucide React (icônes)

### Backend
- Django REST Framework
- API endpoints pour les statistiques
- Système d'authentification JWT
- Gestion multi-site/multi-tenant

## Maintenance

### Logs
Les erreurs sont loggées dans la console pour le débogage :
```tsx
console.error('Erreur lors de la récupération des statistiques:', error);
```

### Performance
- Utilisation de `Promise.allSettled` pour les requêtes parallèles
- Gestion des erreurs individuelles sans bloquer l'ensemble
- État de chargement pour éviter les clignotements

### Sécurité
- Vérification du token d'authentification
- Headers d'autorisation sur toutes les requêtes
- Validation des données reçues
