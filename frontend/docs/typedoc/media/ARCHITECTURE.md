# 🏗️ Architecture de l'Application

## Vue d'ensemble

L'application Pont Bascule CCA est construite avec une architecture moderne basée sur React et TypeScript, utilisant des patterns de conception éprouvés pour assurer la maintenabilité et la scalabilité.

## 🎯 Technologies Principales

### Frontend Core
- **React 19.1.1** - Framework UI principal
- **TypeScript** - Typage statique
- **Vite** - Build tool et serveur de développement
- **Tailwind CSS** - Framework CSS utilitaire

### PWA & Offline
- **Vite PWA Plugin** - Configuration PWA
- **Workbox** - Service Worker et caching
- **IndexedDB** - Stockage local des données
- **Background Sync** - Synchronisation en arrière-plan

### État et Données
- **React Context API** - Gestion d'état global
- **Axios** - Client HTTP avec interceptors
- **React Hook Form** - Gestion des formulaires
- **Zod** - Validation de schémas

### UI/UX
- **Headless UI** - Composants accessibles
- **Heroicons** - Icônes SVG
- **Chart.js** - Graphiques et visualisations
- **React Router** - Navigation SPA

## 🏛️ Architecture Générale

```
┌─────────────────────────────────────────────────────────────┐
│                    APPLICATION LAYER                        │
├─────────────────────────────────────────────────────────────┤
│  Pages (Routes)                                             │
│  ├── DashboardPage                                          │
│  ├── WeighingPage                                           │
│  ├── OfflineManagementPage                                  │
│  └── ...                                                    │
├─────────────────────────────────────────────────────────────┤
│  Components                                                 │
│  ├── Layout                                                 │
│  ├── OfflineIndicator                                       │
│  ├── SyncModal                                              │
│  └── ...                                                    │
├─────────────────────────────────────────────────────────────┤
│  Contexts (State Management)                               │
│  ├── AuthContext                                            │
│  ├── ConnectionContext                                      │
│  ├── WeighingContext                                        │
│  └── ...                                                    │
├─────────────────────────────────────────────────────────────┤
│  Hooks (Custom Logic)                                       │
│  ├── useOffline                                             │
│  ├── useBackgroundSync                                      │
│  ├── useSyncModal                                           │
│  └── ...                                                    │
├─────────────────────────────────────────────────────────────┤
│  Services (Business Logic)                                 │
│  ├── api.ts                                                 │
│  ├── offlineStorage.ts                                      │
│  ├── syncService.ts                                         │
│  ├── connectionDetector.ts                                  │
│  └── ...                                                    │
├─────────────────────────────────────────────────────────────┤
│  Utils & Types                                              │
│  ├── types/                                                 │
│  ├── utils/                                                 │
│  └── config/                                                │
└─────────────────────────────────────────────────────────────┘
```

## 🔄 Flux de Données

### Mode Online
```
User Action → Component → Hook → Service → API → Backend
                ↓
            State Update → Context → Component Re-render
```

### Mode Offline
```
User Action → Component → Hook → Service → IndexedDB
                ↓
            State Update → Context → Component Re-render
                ↓
            Background Sync → API (when online)
```

## 🧩 Patterns de Conception

### 1. Context Pattern
Utilisé pour la gestion d'état global :
- `AuthContext` - Authentification et session
- `ConnectionContext` - État de connexion
- `WeighingContext` - Données de pesée courante
- `TenantContext` - Gestion multi-tenant

### 2. Custom Hooks Pattern
Encapsulation de la logique métier :
- `useOffline` - Gestion du mode offline
- `useBackgroundSync` - Synchronisation automatique
- `useSyncModal` - Interface de synchronisation

### 3. Service Layer Pattern
Séparation des responsabilités :
- `api.ts` - Communication HTTP
- `offlineStorage.ts` - Stockage local
- `syncService.ts` - Synchronisation bidirectionnelle

### 4. Repository Pattern
Abstraction de l'accès aux données :
- Interface commune pour données online/offline
- Méthodes CRUD standardisées
- Gestion transparente du cache

## 📁 Structure des Dossiers

```
src/
├── components/           # Composants réutilisables
│   ├── Layout.tsx       # Layout principal
│   ├── OfflineIndicator.tsx
│   ├── SyncModal.tsx
│   └── ...
├── pages/               # Pages de l'application
│   ├── DashboardPage.tsx
│   ├── WeighingPage.tsx
│   ├── OfflineManagementPage.tsx
│   └── ...
├── contexts/            # Contextes React
│   ├── AuthContext.tsx
│   ├── ConnectionContext.tsx
│   └── ...
├── hooks/               # Hooks personnalisés
│   ├── useOffline.ts
│   ├── useBackgroundSync.ts
│   └── ...
├── services/            # Services métier
│   ├── api.ts
│   ├── offlineStorage.ts
│   ├── syncService.ts
│   └── ...
├── types/               # Définitions TypeScript
│   ├── api.ts
│   ├── weighing.ts
│   └── ...
├── utils/               # Utilitaires
│   ├── dateUtils.ts
│   ├── formatUtils.ts
│   └── ...
└── config/              # Configuration
    ├── api.ts
    ├── environment.ts
    └── ...
```

## 🔌 Architecture Offline

### Composants Principaux

1. **ConnectionDetector** - Détection de la connectivité
2. **OfflineStorage** - Stockage local IndexedDB
3. **SyncService** - Synchronisation bidirectionnelle
4. **BackgroundSyncService** - Synchronisation automatique

### Flux de Synchronisation

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Online Mode   │    │  Offline Mode   │    │  Sync Process   │
├─────────────────┤    ├─────────────────┤    ├─────────────────┤
│ • API Calls     │    │ • Local Storage │    │ • Queue Changes │
│ • Real-time     │    │ • Offline Queue │    │ • Upload Data   │
│ • Live Updates  │    │ • Cached Data   │    │ • Download Data │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │ Connection      │
                    │ Detection       │
                    └─────────────────┘
```

## 🎨 Architecture UI/UX

### Design System
- **Tailwind CSS** - Classes utilitaires
- **Headless UI** - Composants accessibles
- **Heroicons** - Système d'icônes cohérent
- **Responsive Design** - Mobile-first

### Composants Réutilisables
- `Button` - Boutons standardisés
- `Modal` - Modales réutilisables
- `Form` - Composants de formulaire
- `Table` - Tables de données
- `LoadingSpinner` - Indicateurs de chargement

## 🔒 Sécurité

### Authentification
- JWT Tokens avec refresh
- 2FA (Two-Factor Authentication)
- Session management
- Auto-logout sur inactivité

### Autorisation
- Système de permissions granulaires
- Multi-tenant avec isolation
- Validation côté client et serveur
- Protection CSRF

## 📊 Performance

### Optimisations
- **Code Splitting** - Chargement à la demande
- **Lazy Loading** - Composants et routes
- **Memoization** - React.memo et useMemo
- **Bundle Optimization** - Tree shaking

### Monitoring
- **Error Boundaries** - Gestion des erreurs
- **Performance Metrics** - Core Web Vitals
- **Logging** - Console et service externe
- **Analytics** - Suivi d'utilisation

## 🚀 Déploiement

### Build Process
1. **TypeScript Compilation** - Vérification des types
2. **Vite Build** - Optimisation et bundling
3. **PWA Generation** - Service Worker et manifest
4. **Asset Optimization** - Images et fonts

### Environments
- **Development** - Hot reload et debugging
- **Staging** - Tests d'intégration
- **Production** - Optimisé et minifié

## 🔧 Configuration

### Variables d'Environnement
```typescript
VITE_API_BASE_URL=https://api.example.com
VITE_APP_NAME=Pont Bascule CCA
VITE_PWA_ENABLED=true
VITE_OFFLINE_ENABLED=true
```

### Configuration PWA
```typescript
// vite.config.ts
export default defineConfig({
  plugins: [
    VitePWA({
      registerType: 'autoUpdate',
      workbox: {
        globPatterns: ['**/*.{js,css,html,ico,png,svg}'],
        runtimeCaching: [
          {
            urlPattern: /^https:\/\/api\./,
            handler: 'NetworkFirst',
            options: {
              cacheName: 'api-cache',
              expiration: {
                maxEntries: 100,
                maxAgeSeconds: 60 * 60 * 24 // 24h
              }
            }
          }
        ]
      }
    })
  ]
})
```

## 📈 Évolutivité

### Scalabilité Horizontale
- Architecture modulaire
- Services découplés
- Cache distribué
- Load balancing

### Maintenance
- Tests automatisés
- Documentation complète
- Code review process
- Monitoring continu

---

*Cette architecture est conçue pour évoluer avec les besoins de l'application tout en maintenant la performance et la maintenabilité.*
