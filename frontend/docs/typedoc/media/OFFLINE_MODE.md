# 🔌 Mode Offline - Documentation Technique

## Vue d'ensemble

Le mode offline de l'application Pont Bascule CCA est une fonctionnalité avancée qui permet aux utilisateurs de continuer à travailler sans connexion internet. Il utilise une architecture hybride combinant stockage local, synchronisation intelligente et détection robuste de la connectivité.

## 🏗️ Architecture Offline

### Composants Principaux

```
┌─────────────────────────────────────────────────────────────┐
│                    OFFLINE ARCHITECTURE                     │
├─────────────────────────────────────────────────────────────┤
│  Connection Detection                                       │
│  ├── connectionDetector.ts                                 │
│  ├── hybrid ping (local + internet)                        │
│  └── cache busting                                         │
├─────────────────────────────────────────────────────────────┤
│  Local Storage                                             │
│  ├── offlineStorage.ts (IndexedDB)                         │
│  ├── reference data cache                                  │
│  ├── sync queue management                                 │
│  └── conflict resolution                                   │
├─────────────────────────────────────────────────────────────┤
│  Synchronization                                           │
│  ├── syncService.ts (bidirectional sync)                 │
│  ├── backgroundSyncService.ts (automatic sync)            │
│  ├── conflict resolution                                    │
│  └── error handling                                        │
├─────────────────────────────────────────────────────────────┤
│  UI Components                                             │
│  ├── OfflineIndicator.tsx                                 │
│  ├── SyncModal.tsx                                         │
│  ├── OfflineManagementPage.tsx                             │
│  └── ConnectionStatusBadge.tsx                             │
└─────────────────────────────────────────────────────────────┘
```

### Flux de Données

#### Mode Online
```
User Action → Component → Hook → Service → API → Backend
                ↓
            State Update → Context → Component Re-render
                ↓
            Cache Update → IndexedDB
```

#### Mode Offline
```
User Action → Component → Hook → Service → IndexedDB
                ↓
            State Update → Context → Component Re-render
                ↓
            Queue Update → Sync Queue
```

#### Synchronisation
```
Sync Trigger → SyncService → Upload Queue → API
                ↓
            Download Data → IndexedDB → State Update
                ↓
            Conflict Resolution → User Choice
```

## 🔍 Détection de Connexion

### Service de Détection

#### `connectionDetector.ts`
**Fonctionnalités** :
- **Ping hybride** : Test local + internet
- **Cache busting** : Paramètres anti-cache
- **Monitoring continu** : Vérification périodique
- **Fallback intelligent** : Détection de dégradation

**Configuration** :
```typescript
class ConnectionDetectorService {
  private PING_INTERVAL = 10000; // 10 secondes
  private PING_TIMEOUT = 3000;   // 3 secondes
  private ENDPOINTS = [
    '/weighing/api/pesees/',           // API locale
    'https://www.google.com/favicon.ico' // Internet test
  ];
}
```

**Algorithme de Détection** :
```typescript
async pingServer(): Promise<boolean> {
  try {
    // 1. Test internet d'abord
    const internetResponse = await fetch('https://www.google.com/favicon.ico', {
      method: 'HEAD',
      cache: 'no-store',
      headers: {
        'Cache-Control': 'no-cache, no-store, must-revalidate',
        'Pragma': 'no-cache',
        'Expires': '0'
      }
    });
    
    if (!internetResponse.ok) {
      throw new Error('Internet not available');
    }
    
    // 2. Test API locale
    const localResponse = await fetch('/weighing/api/pesees/', {
      method: 'HEAD',
      cache: 'no-store',
      headers: {
        'Cache-Control': 'no-cache, no-store, must-revalidate',
        'Pragma': 'no-cache',
        'Expires': '0'
      }
    });
    
    return localResponse.ok;
    
  } catch (error) {
    return false;
  }
}
```

### Context de Connexion

#### `ConnectionContext.tsx`
**Fonctionnalités** :
- **État global** de connexion
- **Événements** de changement de statut
- **Force check** manuel
- **Métadonnées** de connexion

**Utilisation** :
```tsx
const { isOnline, lastChecked, method, forceCheck } = useConnection();

// Vérification forcée
const handleForceCheck = async () => {
  const result = await forceCheck();
  console.log('Connection check result:', result);
};
```

## 💾 Stockage Local

### Service de Stockage

#### `offlineStorage.ts`
**Architecture IndexedDB** :
```typescript
interface DatabaseSchema {
  // Données de référence
  camions: Camion[];
  chauffeurs: Chauffeur[];
  produits: Produit[];
  clients: Client[];
  fournisseurs: Fournisseur[];
  
  // Données opérationnelles
  pesees: Pesée[];
  tickets: Ticket[];
  
  // Queue de synchronisation
  sync_queue: SyncQueueItem[];
  
  // Métadonnées
  metadata: {
    lastSync: Date;
    offlineMode: boolean;
    version: string;
  };
}
```

**Méthodes Principales** :
```typescript
class OfflineStorageService {
  // Initialisation
  async init(): Promise<void>
  
  // Données de référence
  async saveReferenceData(storeName: string, data: any[]): Promise<void>
  async getReferenceData<T>(storeName: string): Promise<T[]>
  
  // Queue de synchronisation
  async addToSyncQueue(item: SyncQueueItem): Promise<void>
  async getSyncQueue(): Promise<SyncQueueItem[]>
  async removeFromSyncQueue(id: string): Promise<void>
  
  // Pesées offline
  async saveOfflinePesee(pesee: Pesée): Promise<void>
  async getOfflinePesees(): Promise<Pesée[]>
  
  // Préférences
  async setOfflineMode(enabled: boolean): Promise<void>
  async getOfflineMode(): Promise<boolean>
  
  // Nettoyage
  async clearAllData(): Promise<void>
}
```

### Gestion des Données

#### Types de Données Stockées

**Données de Référence** (Read-only) :
- Camions et véhicules
- Chauffeurs
- Produits et matières
- Clients et fournisseurs
- Sites et emplacements

**Données Opérationnelles** (Read/Write) :
- Pesées créées/modifiées
- Tickets générés
- Analyses qualité
- Commentaires et notes

**Métadonnées** :
- Dernière synchronisation
- Mode offline activé
- Version des données
- Statistiques d'utilisation

#### Stratégies de Cache

**Cache-First** (Données de référence) :
```typescript
async getReferenceData<T>(storeName: string): Promise<T[]> {
  // 1. Vérifier le cache local
  const cached = await this.getFromIndexedDB(storeName);
  if (cached && cached.length > 0) {
    return cached;
  }
  
  // 2. Fallback vers API si disponible
  if (this.isOnline()) {
    const fresh = await this.api.get(`/${storeName}`);
    await this.saveReferenceData(storeName, fresh);
    return fresh;
  }
  
  // 3. Retourner cache vide si offline
  return [];
}
```

**Network-First** (Données opérationnelles) :
```typescript
async getOperationalData<T>(endpoint: string): Promise<T[]> {
  try {
    // 1. Essayer l'API d'abord
    const fresh = await this.api.get(endpoint);
    return fresh;
  } catch (error) {
    // 2. Fallback vers cache si offline
    const cached = await this.getFromIndexedDB(endpoint);
    return cached || [];
  }
}
```

## 🔄 Synchronisation

### Service de Synchronisation

#### `syncService.ts`
**Architecture de Sync** :
```typescript
interface SyncResult {
  uploaded: number;      // Éléments uploadés
  downloaded: number;    // Éléments téléchargés
  errors: string[];      // Erreurs rencontrées
  conflicts: number;     // Conflits détectés
  duration: number;      // Durée de la sync
}

class SyncService {
  // Synchronisation complète
  async sync(): Promise<SyncResult>
  
  // Synchronisation forcée
  async forceFullSync(): Promise<SyncResult>
  
  // Upload des changements
  async uploadPendingChanges(): Promise<number>
  
  // Download des données
  async downloadReferenceData(): Promise<number>
  
  // Résolution des conflits
  async resolveConflicts(conflicts: Conflict[]): Promise<void>
}
```

**Algorithme de Synchronisation** :
```typescript
async sync(): Promise<SyncResult> {
  const result: SyncResult = {
    uploaded: 0,
    downloaded: 0,
    errors: [],
    conflicts: 0,
    duration: 0
  };
  
  const startTime = Date.now();
  
  try {
    // 1. Upload des changements en attente
    result.uploaded = await this.uploadPendingChanges();
    
    // 2. Download des données de référence
    result.downloaded = await this.downloadReferenceData();
    
    // 3. Résolution des conflits
    const conflicts = await this.detectConflicts();
    result.conflicts = conflicts.length;
    await this.resolveConflicts(conflicts);
    
    // 4. Mise à jour des métadonnées
    await this.updateSyncMetadata();
    
  } catch (error) {
    result.errors.push(error.message);
  } finally {
    result.duration = Date.now() - startTime;
  }
  
  return result;
}
```

### Synchronisation en Arrière-plan

#### `backgroundSyncService.ts`
**Fonctionnalités** :
- **Sync automatique** : Toutes les 5 minutes
- **Sync à la reconnexion** : Détection automatique
- **Sync intelligente** : Seulement si nécessaire
- **Monitoring** : Diagnostics et métriques

**Configuration** :
```typescript
class BackgroundSyncService {
  private SYNC_INTERVAL = 5 * 60 * 1000; // 5 minutes
  private RETRY_DELAY = 30 * 1000;       // 30 secondes
  private MAX_RETRIES = 3;                // 3 tentatives
  
  // Démarrage du service
  start(): void {
    this.intervalId = setInterval(() => {
      this.performSync();
    }, this.SYNC_INTERVAL);
  }
  
  // Synchronisation avec retry
  private async performSync(): Promise<void> {
    let retries = 0;
    
    while (retries < this.MAX_RETRIES) {
      try {
        await this.syncService.sync();
        break; // Succès
      } catch (error) {
        retries++;
        if (retries < this.MAX_RETRIES) {
          await this.delay(this.RETRY_DELAY);
        }
      }
    }
  }
}
```

### Gestion des Conflits

#### Types de Conflits
1. **Conflit de modification** : Même objet modifié en local et distant
2. **Conflit de suppression** : Objet supprimé en local mais modifié à distance
3. **Conflit de création** : Même ID généré localement et à distance

#### Résolution des Conflits
```typescript
interface Conflict {
  id: string;
  type: 'MODIFICATION' | 'DELETION' | 'CREATION';
  localData: any;
  remoteData: any;
  timestamp: Date;
}

async resolveConflicts(conflicts: Conflict[]): Promise<void> {
  for (const conflict of conflicts) {
    switch (conflict.type) {
      case 'MODIFICATION':
        // Stratégie : Last-Write-Wins avec notification
        const latest = conflict.localData.updatedAt > conflict.remoteData.updatedAt 
          ? conflict.localData 
          : conflict.remoteData;
        await this.saveData(conflict.id, latest);
        break;
        
      case 'DELETION':
        // Stratégie : Conserver la version distante
        await this.saveData(conflict.id, conflict.remoteData);
        break;
        
      case 'CREATION':
        // Stratégie : Renommer l'ID local
        const newId = this.generateNewId();
        await this.saveData(newId, conflict.localData);
        break;
    }
  }
}
```

## 🎨 Composants UI

### Indicateur Offline

#### `OfflineIndicator.tsx`
**Fonctionnalités** :
- **Statut visuel** : Icône et couleur selon l'état
- **Compteur** : Nombre de changements en attente
- **Actions** : Boutons de sync et mode offline
- **Détails** : Panel expandable avec informations

**États d'Affichage** :
```typescript
const getDisplayState = () => {
  if (!isOnline) {
    return {
      icon: SignalSlashIcon,
      text: 'Hors Ligne',
      color: 'text-red-600',
      bgColor: 'bg-red-50'
    };
  }
  
  if (isOfflineMode) {
    return {
      icon: WifiIcon,
      text: 'Mode Offline Manuel',
      color: 'text-orange-600',
      bgColor: 'bg-orange-50'
    };
  }
  
  if (pendingChanges > 0) {
    return {
      icon: ArrowPathIcon,
      text: `${pendingChanges} changements en attente`,
      color: 'text-blue-600',
      bgColor: 'bg-blue-50'
    };
  }
  
  return null; // Ne pas afficher si tout est OK
};
```

### Modal de Synchronisation

#### `SyncModal.tsx`
**Fonctionnalités** :
- **Progression** : Barre de progression en temps réel
- **Détails** : Log des opérations
- **Erreurs** : Affichage des erreurs
- **Confirmation** : Résumé des résultats

**États de la Modal** :
```typescript
interface SyncModalState {
  isOpen: boolean;
  isSyncing: boolean;
  progress: number;
  currentOperation: string;
  results: SyncResult | null;
  errors: string[];
}
```

### Page de Gestion Offline

#### `OfflineManagementPage.tsx`
**Fonctionnalités** :
- **Diagnostics** : État détaillé du système offline
- **Statistiques** : Métriques de synchronisation
- **Actions** : Boutons pour les opérations manuelles
- **Nettoyage** : Options de maintenance

**Sections Principales** :
1. **Statut de Connexion** : Indicateur et bouton de vérification
2. **Données Locales** : Compteurs et statistiques
3. **Queue de Synchronisation** : Éléments en attente
4. **Actions** : Sync, nettoyage, réinitialisation

## 🎣 Hooks Offline

### Hook Principal

#### `useOffline`
**Fonctionnalités** :
- **État de connexion** : Online/offline
- **Mode offline** : Manuel/automatique
- **Données offline** : Métadonnées et statut
- **Actions** : Toggle, refresh, sync

**Utilisation** :
```tsx
const MyComponent = () => {
  const { 
    isOnline, 
    isOfflineMode, 
    toggleOfflineMode,
    offlineData 
  } = useOffline();
  
  return (
    <div>
      <p>Connexion: {isOnline ? 'En ligne' : 'Hors ligne'}</p>
      <p>Mode offline: {isOfflineMode ? 'Activé' : 'Désactivé'}</p>
      <p>Changements en attente: {offlineData.pendingChanges}</p>
      <button onClick={toggleOfflineMode}>
        {isOfflineMode ? 'Désactiver' : 'Activer'} le mode offline
      </button>
    </div>
  );
};
```

### Hook de Statut

#### `useOfflineStatus`
**Fonctionnalités** :
- **Message de statut** : Texte descriptif
- **Couleur de statut** : Classes CSS
- **Capacité de sync** : Peut-on synchroniser ?
- **Métadonnées** : Dernière sync, compteurs

### Hook de Synchronisation

#### `useBackgroundSync`
**Fonctionnalités** :
- **Contrôle du service** : Start/stop
- **Sync forcée** : Déclenchement manuel
- **Diagnostics** : Métriques et statut
- **Nettoyage** : Maintenance du système

## 🔧 Configuration

### Variables d'Environnement

```bash
# .env
VITE_OFFLINE_ENABLED=true
VITE_SYNC_INTERVAL=300000          # 5 minutes
VITE_CACHE_SIZE=100                # Nombre d'éléments en cache
VITE_SYNC_TIMEOUT=30000            # 30 secondes
VITE_CONNECTION_CHECK_INTERVAL=10000 # 10 secondes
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
              },
              networkTimeoutSeconds: 3
            }
          }
        ]
      }
    })
  ]
});
```

## 🧪 Tests

### Tests Unitaires

#### Test du Service de Stockage
```typescript
describe('OfflineStorageService', () => {
  let service: OfflineStorageService;
  
  beforeEach(async () => {
    service = new OfflineStorageService();
    await service.init();
  });
  
  it('should save and retrieve data', async () => {
    const testData = [{ id: 1, name: 'test' }];
    await service.saveReferenceData('test', testData);
    const retrieved = await service.getReferenceData('test');
    expect(retrieved).toEqual(testData);
  });
  
  it('should manage sync queue', async () => {
    const item: SyncQueueItem = {
      id: 'test-id',
      type: 'CREATE',
      endpoint: '/test',
      data: { test: true },
      timestamp: new Date(),
      retryCount: 0,
      status: 'pending'
    };
    
    await service.addToSyncQueue(item);
    const queue = await service.getSyncQueue();
    expect(queue).toContain(item);
  });
});
```

#### Test du Service de Synchronisation
```typescript
describe('SyncService', () => {
  let syncService: SyncService;
  let mockApi: jest.Mocked<ApiService>;
  
  beforeEach(() => {
    mockApi = createMockApiService();
    syncService = new SyncService(mockApi);
  });
  
  it('should sync pending changes', async () => {
    // Setup mock data
    const pendingChanges = [
      { id: '1', type: 'CREATE', data: { test: true } }
    ];
    
    mockApi.post.mockResolvedValue({ success: true });
    
    // Execute sync
    const result = await syncService.uploadPendingChanges();
    
    // Verify
    expect(result).toBe(1);
    expect(mockApi.post).toHaveBeenCalledWith('/test', { test: true });
  });
});
```

### Tests d'Intégration

#### Test du Mode Offline Complet
```typescript
describe('Offline Mode Integration', () => {
  it('should work offline and sync when online', async () => {
    // 1. Simuler offline
    mockConnection(false);
    
    // 2. Créer une pesée offline
    const pesee = await createPeseeOffline({
      vehicule: 'AB-123-CD',
      poids: 1000
    });
    
    // 3. Vérifier qu'elle est en queue
    const queue = await getSyncQueue();
    expect(queue).toContain(pesee);
    
    // 4. Simuler retour online
    mockConnection(true);
    
    // 5. Déclencher sync
    const result = await triggerSync();
    
    // 6. Vérifier sync réussie
    expect(result.uploaded).toBe(1);
    expect(queue.length).toBe(0);
  });
});
```

## 🐛 Debugging

### Outils de Debug

#### Logs de Debug
```typescript
// Activation des logs détaillés
const DEBUG_OFFLINE = import.meta.env.VITE_DEBUG_OFFLINE === 'true';

if (DEBUG_OFFLINE) {
  console.log('🔌 Offline mode activated');
  console.log('📊 Pending changes:', pendingChanges);
  console.log('🔄 Sync status:', syncStatus);
}
```

#### Composant de Debug
```tsx
const OfflineDebugPanel = () => {
  const { isOnline, lastChecked } = useConnection();
  const { pendingChanges, lastSync } = useOfflineStatus();
  
  return (
    <div className="fixed bottom-4 right-4 bg-gray-800 text-white p-4 rounded">
      <h3>Debug Offline</h3>
      <p>Online: {isOnline ? 'Yes' : 'No'}</p>
      <p>Last checked: {lastChecked?.toLocaleTimeString()}</p>
      <p>Pending: {pendingChanges}</p>
      <p>Last sync: {lastSync?.toLocaleTimeString()}</p>
    </div>
  );
};
```

### Métriques de Performance

#### Monitoring de la Sync
```typescript
class SyncMetrics {
  private metrics: Map<string, number> = new Map();
  
  recordSyncDuration(duration: number): void {
    this.metrics.set('lastSyncDuration', duration);
  }
  
  recordSyncSize(size: number): void {
    this.metrics.set('lastSyncSize', size);
  }
  
  getMetrics(): Record<string, number> {
    return Object.fromEntries(this.metrics);
  }
}
```

## 🚀 Optimisations

### Performance

#### Lazy Loading des Données
```typescript
// Chargement paresseux des données de référence
const loadReferenceData = async (storeName: string) => {
  const cached = await offlineStorage.getReferenceData(storeName);
  if (cached.length > 0) {
    return cached; // Retourner immédiatement le cache
  }
  
  // Charger en arrière-plan si online
  if (isOnline) {
    loadReferenceDataInBackground(storeName);
  }
  
  return [];
};
```

#### Compression des Données
```typescript
// Compression des données avant stockage
const compressData = (data: any): string => {
  return JSON.stringify(data);
};

const decompressData = <T>(compressed: string): T => {
  return JSON.parse(compressed);
};
```

### Gestion de la Mémoire

#### Nettoyage Automatique
```typescript
class MemoryManager {
  private MAX_CACHE_SIZE = 1000;
  
  async cleanupOldData(): Promise<void> {
    const stores = ['pesees', 'tickets', 'analyses'];
    
    for (const store of stores) {
      const data = await offlineStorage.getReferenceData(store);
      if (data.length > this.MAX_CACHE_SIZE) {
        // Garder seulement les plus récents
        const recent = data
          .sort((a, b) => b.updatedAt - a.updatedAt)
          .slice(0, this.MAX_CACHE_SIZE);
        
        await offlineStorage.saveReferenceData(store, recent);
      }
    }
  }
}
```

---

*Cette documentation technique est maintenue à jour avec chaque modification du système offline.*
