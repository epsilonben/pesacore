# 📱 Mode Offline - Pesacore

## 🎯 Vue d'ensemble

Le mode offline de l'application Pesacore permet aux utilisateurs de continuer à travailler même sans connexion internet. Les données sont synchronisées automatiquement dès que la connexion est rétablie.

## ✨ Fonctionnalités

### 🔄 **Synchronisation Automatique**
- **Détection de connexion** : Activation automatique du mode offline en cas de perte de connexion
- **Synchronisation en arrière-plan** : Sync automatique toutes les 5 minutes quand en ligne
- **Synchronisation manuelle** : Possibilité de déclencher une sync à tout moment
- **Gestion des conflits** : Résolution automatique des conflits de données

### 📱 **Mode Offline Manuel**
- **Activation manuelle** : L'utilisateur peut forcer le mode offline
- **Indicateur visuel** : Barre de statut en haut de l'écran
- **Notifications** : Alertes pour les changements en attente de synchronisation

### 💾 **Stockage Local**
- **IndexedDB** : Stockage robuste des données offline
- **Données de référence** : Camions, chauffeurs, produits, clients, etc.
- **Données opérationnelles** : Pesées, tickets, analyses qualité
- **Queue de synchronisation** : Gestion des changements en attente

## 🚀 Utilisation

### **Activation du Mode Offline**

#### Automatique
Le mode offline s'active automatiquement quand :
- La connexion internet est perdue
- Le serveur n'est pas accessible
- Les requêtes API échouent

#### Manuel
1. Cliquer sur l'indicateur de statut en haut de l'écran
2. Sélectionner "Passer offline"
3. Confirmer l'activation

### **Synchronisation des Données**

#### Automatique
- **En arrière-plan** : Toutes les 5 minutes quand en ligne
- **À la reconnexion** : Sync immédiate des changements en attente
- **Proposée** : Notification pour confirmer la synchronisation

#### Manuelle
1. Cliquer sur le bouton "Sync" dans l'indicateur de statut
2. Ou aller dans **Gestion Hors Ligne** (`/offline-management`)
3. Cliquer sur "Synchroniser maintenant"

### **Gestion des Données Offline**

#### Accès à la Gestion
1. Aller dans **Gestion Hors Ligne** depuis le menu principal
2. Ou cliquer sur "Gérer offline" dans l'indicateur de statut

#### Fonctionnalités Disponibles
- **Statut de connexion** : Voir l'état actuel
- **Statistiques** : Nombre de changements en attente
- **Synchronisation** : Déclencher une sync manuelle
- **Nettoyage** : Supprimer les données anciennes
- **Diagnostics** : Informations techniques détaillées

## 📊 Données Synchronisées

### **Données de Référence** (Lecture seule)
- ✅ Camions et remorques
- ✅ Chauffeurs et convoyeurs
- ✅ Produits et conditionnements
- ✅ Clients et fournisseurs
- ✅ Exportateurs et transporteurs
- ✅ Sites et configurations

### **Données Opérationnelles** (Lecture/Écriture)
- ✅ Pesées en cours et historiques
- ✅ Tickets de pesée
- ✅ Analyses qualité
- ✅ Observations et commentaires

### **Données Non Synchronisées**
- ❌ Statistiques (nécessitent des calculs serveur)
- ❌ Rapports (nécessitent des calculs serveur)
- ❌ Gestion des utilisateurs (nécessite des permissions serveur)
- ❌ Paramètres système (nécessite des permissions serveur)

## 🔧 Configuration

### **Paramètres de Synchronisation**

```typescript
// Configuration par défaut
{
  enabled: true,                    // Synchronisation automatique activée
  interval: 5 * 60 * 1000,         // Intervalle : 5 minutes
  retryAttempts: 3,                // Nombre de tentatives en cas d'erreur
  retryDelay: 30 * 1000,           // Délai entre tentatives : 30 secondes
  minPendingChanges: 1,            // Minimum de changements pour déclencher une sync
  maxSyncDuration: 2 * 60 * 1000   // Durée maximale d'une sync : 2 minutes
}
```

### **Taille du Stockage**
- **Limite par défaut** : 10 MB
- **Nettoyage automatique** : Données > 30 jours supprimées
- **Compression** : Données compressées pour optimiser l'espace

## 🎨 Interface Utilisateur

### **Indicateur de Statut**
- **Position** : En haut de l'écran, fixe
- **Couleurs** :
  - 🟢 Vert : Mode en ligne
  - 🟠 Orange : Mode offline manuel
  - 🔴 Rouge : Mode offline automatique (pas de connexion)

### **Notifications**
- **Synchronisation réussie** : Notification verte avec détails
- **Erreur de synchronisation** : Notification rouge avec message d'erreur
- **Changements en attente** : Badge avec nombre de changements

### **Modal de Synchronisation**
- **Confirmation** : Demande de confirmation avant sync
- **Progression** : Barre de progression en temps réel
- **Résultats** : Détails de la synchronisation
- **Options** : Synchronisation complète ou incrémentale

## 🛠️ Développement

### **Architecture**

```
frontend/src/
├── services/
│   ├── offlineStorage.ts      # Stockage IndexedDB
│   ├── syncService.ts         # Synchronisation bidirectionnelle
│   ├── backgroundSyncService.ts # Sync en arrière-plan
│   └── api.ts                 # API adaptée pour offline
├── hooks/
│   ├── useOffline.ts          # Hook principal offline
│   └── useBackgroundSync.ts   # Hook sync arrière-plan
├── components/
│   ├── OfflineIndicator.tsx   # Indicateur de statut
│   └── SyncModal.tsx          # Modal de synchronisation
└── pages/
    ├── OfflineManagementPage.tsx # Page de gestion
    └── OfflineTestPage.tsx       # Page de test
```

### **Services Principaux**

#### `OfflineStorageService`
- Gestion de la base de données IndexedDB
- CRUD operations pour toutes les données
- Queue de synchronisation
- Métadonnées de synchronisation

#### `SyncService`
- Synchronisation bidirectionnelle
- Résolution des conflits
- Gestion des erreurs
- Types de synchronisation (complète/incrémentale)

#### `BackgroundSyncService`
- Synchronisation automatique en arrière-plan
- Gestion des tentatives et délais
- Monitoring et diagnostics
- Nettoyage automatique

### **Hooks React**

#### `useOffline()`
```typescript
const {
  isOnline,           // État de la connexion
  isOfflineMode,      // Mode offline manuel
  offlineData,        // Données offline
  setOfflineMode,     // Changer le mode offline
  toggleOfflineMode,  // Basculer le mode offline
  refreshOfflineData  // Actualiser les données
} = useOffline();
```

#### `useBackgroundSync()`
```typescript
const {
  status,             // Statut de la sync arrière-plan
  start,              // Démarrer la sync automatique
  stop,               // Arrêter la sync automatique
  forceSync,          // Forcer une synchronisation
  getDiagnostics      // Obtenir les diagnostics
} = useBackgroundSync();
```

### **Événements Personnalisés**

```typescript
// Événements émis par le système offline
window.addEventListener('sync-start', handleSyncStart);
window.addEventListener('sync-success', handleSyncSuccess);
window.addEventListener('sync-error', handleSyncError);
window.addEventListener('sync-complete', handleSyncComplete);
window.addEventListener('connection-restored', handleConnectionRestored);
window.addEventListener('offline-mode-changed', handleOfflineModeChanged);
window.addEventListener('request-sync', handleRequestSync);
window.addEventListener('open-offline-management', handleOpenOfflineManagement);
```

## 🧪 Tests

### **Page de Test**
Utilisez la page `/offline-test` pour tester les fonctionnalités offline :

```typescript
// Accédez à la page de test
// http://localhost:3000/offline-test

// Ou naviguez programmatiquement
import { useNavigate } from 'react-router-dom';
const navigate = useNavigate();
navigate('/offline-test');
```

### **Tests Disponibles**
- ✅ Test du stockage offline
- ✅ Test du service de synchronisation
- ✅ Test de la synchronisation en arrière-plan
- ✅ Simulation du mode offline
- ✅ Contrôles manuels

### **Tests Automatisés**
```bash
# Tests unitaires
npm test -- --testPathPattern=offline

# Tests d'intégration
npm run test:integration -- offline
```

## 🐛 Dépannage

### **Problèmes Courants**

#### 1. **Mode offline ne s'active pas**
- Vérifier la connexion internet
- Vérifier les logs de la console
- Redémarrer l'application

#### 2. **Synchronisation échoue**
- Vérifier la connexion internet
- Vérifier les permissions API
- Consulter les logs d'erreur
- Essayer une synchronisation forcée

#### 3. **Données manquantes offline**
- Vérifier que les données ont été mises en cache
- Effectuer une synchronisation complète
- Vérifier l'espace de stockage disponible

#### 4. **Performance lente**
- Nettoyer les données anciennes
- Vérifier la taille du stockage
- Redémarrer la synchronisation en arrière-plan

### **Logs et Diagnostics**

#### Console du Navigateur
```javascript
// Activer les logs détaillés
localStorage.setItem('debug', 'offline:*');

// Voir les diagnostics
const diagnostics = await backgroundSyncService.getDiagnostics();
console.log(diagnostics);
```

#### Outils de Développement
1. **Application** → **Storage** → **IndexedDB** : Voir les données stockées
2. **Network** : Vérifier les requêtes de synchronisation
3. **Console** : Voir les logs et erreurs

## 📈 Métriques et Monitoring

### **Métriques Disponibles**
- Nombre de synchronisations réussies
- Nombre d'erreurs de synchronisation
- Taille du stockage local
- Nombre de changements en attente
- Temps de synchronisation moyen

### **Alertes**
- Erreurs de synchronisation répétées
- Stockage local plein (> 80%)
- Changements en attente > 100
- Synchronisation > 5 minutes

## 🔒 Sécurité

### **Données Sensibles**
- Les tokens d'authentification ne sont pas stockés offline
- Les données sensibles sont chiffrées localement
- Nettoyage automatique des données anciennes

### **Permissions**
- Seuls les utilisateurs authentifiés peuvent utiliser le mode offline
- Les permissions sont vérifiées à chaque synchronisation
- Les données sont filtrées selon les permissions utilisateur

## 📚 Ressources

### **Documentation Technique**
- [IndexedDB API](https://developer.mozilla.org/en-US/docs/Web/API/IndexedDB_API)
- [Service Workers](https://developer.mozilla.org/en-US/docs/Web/API/Service_Worker_API)
- [PWA Guidelines](https://web.dev/progressive-web-apps/)

### **Outils de Développement**
- [Chrome DevTools](https://developers.google.com/web/tools/chrome-devtools)
- [Lighthouse PWA Audit](https://developers.google.com/web/tools/lighthouse)
- [Workbox](https://developers.google.com/web/tools/workbox)

---

**🎉 Le mode offline de Pesacore est maintenant entièrement fonctionnel !**

Pour toute question ou problème, consultez les logs de la console ou contactez l'équipe de développement.
