# ⚙️ Documentation des Services

## Vue d'ensemble

Les services de l'application Pont Bascule CCA encapsulent la logique métier et gèrent les interactions avec les APIs, le stockage local et les fonctionnalités offline.

## 🔌 Services Principaux

### API Services

#### `api.ts`
**Description** : Service principal pour les appels API avec gestion offline
**Fonctionnalités** :
- Configuration Axios avec interceptors
- Gestion automatique des tokens JWT
- Refresh automatique des tokens
- Mode offline avec queue de synchronisation
- Gestion des erreurs réseau

**Méthodes principales** :
```typescript
class ApiService {
  // Configuration
  constructor()
  setAuthToken(token: string): void
  clearAuthToken(): void
  
  // Requêtes HTTP
  get<T>(url: string, config?: AxiosRequestConfig): Promise<T>
  post<T>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T>
  put<T>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T>
  patch<T>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T>
  delete<T>(url: string, config?: AxiosRequestConfig): Promise<T>
  
  // Gestion offline
  setOfflineMode(enabled: boolean): void
  getOfflineMode(): boolean
  getOfflineData(): any
  getPendingChangesCount(): number
}
```

**Utilisation** :
```typescript
import { apiService } from '@/services/api';

// Requête GET
const data = await apiService.get('/weighing/pesees');

// Requête POST avec gestion offline
const result = await apiService.post('/weighing/pesees', peseeData);
```

#### `weighing.ts`
**Description** : Service spécialisé pour les opérations de pesée
**Fonctionnalités** :
- CRUD des pesées
- Gestion des tickets
- Validation des données
- Support offline

**Méthodes** :
```typescript
interface WeighingService {
  // Pesées
  getPesees(params?: GetPeseesParams): Promise<PaginatedResponse<Pesée>>
  getPesee(id: string): Promise<Pesée>
  createPesee(data: CreatePeseeData): Promise<Pesée>
  updatePesee(id: string, data: UpdatePeseeData): Promise<Pesée>
  deletePesee(id: string): Promise<void>
  
  // Tickets
  getTickets(params?: GetTicketsParams): Promise<PaginatedResponse<Ticket>>
  createTicket(data: CreateTicketData): Promise<Ticket>
}
```

### Offline Services

#### `offlineStorage.ts`
**Description** : Service de stockage local avec IndexedDB
**Fonctionnalités** :
- Stockage des données de référence
- Queue de synchronisation
- Gestion des conflits
- Persistance des préférences

**Méthodes principales** :
```typescript
class OfflineStorageService {
  // Initialisation
  init(): Promise<void>
  
  // Données de référence
  saveReferenceData(storeName: string, data: any[]): Promise<void>
  getReferenceData<T>(storeName: string): Promise<T[]>
  
  // Queue de synchronisation
  addToSyncQueue(item: SyncQueueItem): Promise<void>
  getSyncQueue(): Promise<SyncQueueItem[]>
  removeFromSyncQueue(id: string): Promise<void>
  clearSyncQueue(): Promise<void>
  
  // Pesées offline
  saveOfflinePesee(pesee: Pesée): Promise<void>
  getOfflinePesees(): Promise<Pesée[]>
  deleteOfflinePesee(id: string): Promise<void>
  
  // Préférences
  setOfflineMode(enabled: boolean): Promise<void>
  getOfflineMode(): Promise<boolean>
  
  // Nettoyage
  clearAllData(): Promise<void>
}
```

**Utilisation** :
```typescript
import { offlineStorage } from '@/services/offlineStorage';

// Sauvegarder des données
await offlineStorage.saveReferenceData('camions', camionsData);

// Récupérer des données
const camions = await offlineStorage.getReferenceData('camions');

// Ajouter à la queue de sync
await offlineStorage.addToSyncQueue({
  id: 'unique-id',
  type: 'CREATE',
  endpoint: '/weighing/pesees',
  data: peseeData,
  timestamp: new Date(),
  retryCount: 0,
  status: 'pending'
});
```

#### `syncService.ts`
**Description** : Service de synchronisation bidirectionnelle
**Fonctionnalités** :
- Upload des changements en attente
- Download des données de référence
- Résolution des conflits
- Gestion des erreurs

**Méthodes** :
```typescript
class SyncService {
  // Synchronisation
  sync(): Promise<SyncResult>
  forceFullSync(): Promise<SyncResult>
  
  // Upload
  uploadPendingChanges(): Promise<number>
  
  // Download
  downloadReferenceData(): Promise<number>
  
  // Conflits
  resolveConflicts(conflicts: Conflict[]): Promise<void>
  
  // Statut
  getSyncStatus(): SyncStatus
  getLastSyncTime(): Date | null
}
```

#### `backgroundSyncService.ts`
**Description** : Service de synchronisation en arrière-plan
**Fonctionnalités** :
- Synchronisation automatique périodique
- Gestion des diagnostics
- Nettoyage automatique
- Monitoring des performances

**Méthodes** :
```typescript
class BackgroundSyncService {
  // Contrôle
  start(): void
  stop(): void
  isRunning(): boolean
  
  // Synchronisation
  syncNow(): Promise<SyncResult>
  
  // Diagnostics
  getDiagnostics(): Promise<SyncDiagnostics>
  
  // Nettoyage
  cleanup(): Promise<void>
}
```

### Connection Services

#### `connectionDetector.ts`
**Description** : Service de détection de connexion robuste
**Fonctionnalités** :
- Ping multi-endpoints
- Détection hybride (local + internet)
- Cache busting agressif
- Monitoring continu

**Méthodes** :
```typescript
class ConnectionDetectorService {
  // Contrôle
  start(): void
  stop(): void
  
  // Vérification
  checkConnection(): Promise<boolean>
  forceCheck(): Promise<boolean>
  
  // Statut
  isOnline(): boolean
  getLastChecked(): Date | null
  getMethod(): string
  
  // Événements
  onStatusChange(callback: (isOnline: boolean) => void): void
}
```

**Utilisation** :
```typescript
import { connectionDetector } from '@/services/connectionDetector';

// Démarrer la détection
connectionDetector.start();

// Vérifier manuellement
const isOnline = await connectionDetector.checkConnection();

// Écouter les changements
connectionDetector.onStatusChange((online) => {
  console.log('Connexion:', online ? 'Online' : 'Offline');
});
```

### Authentication Services

#### `auth.ts`
**Description** : Service d'authentification
**Fonctionnalités** :
- Login/logout
- Gestion des tokens
- Refresh automatique
- 2FA support

**Méthodes** :
```typescript
interface AuthService {
  // Authentification
  login(credentials: LoginCredentials): Promise<AuthResult>
  logout(): Promise<void>
  
  // Tokens
  getToken(): string | null
  refreshToken(): Promise<string>
  
  // 2FA
  enable2FA(): Promise<QrCodeData>
  verify2FA(token: string): Promise<boolean>
  
  // Session
  getCurrentUser(): User | null
  isAuthenticated(): boolean
}
```

### Notification Services

#### `notificationService.ts`
**Description** : Service de notifications
**Fonctionnalités** :
- Notifications push
- Notifications in-app
- Gestion des préférences
- Historique des notifications

**Méthodes** :
```typescript
class NotificationService {
  // Notifications
  sendNotification(notification: NotificationData): Promise<void>
  getNotifications(): Promise<Notification[]>
  markAsRead(id: string): Promise<void>
  
  // Push
  requestPermission(): Promise<boolean>
  subscribeToTopic(topic: string): Promise<void>
  
  // Préférences
  updatePreferences(prefs: NotificationPreferences): Promise<void>
}
```

### Export Services

#### `exportService.ts`
**Description** : Service d'export de données
**Fonctionnalités** :
- Export PDF
- Export Excel
- Export CSV
- Templates personnalisables

**Méthodes** :
```typescript
class ExportService {
  // PDF
  exportToPDF(data: any[], template: string): Promise<Blob>
  
  // Excel
  exportToExcel(data: any[], options: ExcelOptions): Promise<Blob>
  
  // CSV
  exportToCSV(data: any[], filename: string): Promise<void>
  
  // Templates
  getTemplates(): Promise<ExportTemplate[]>
  saveTemplate(template: ExportTemplate): Promise<void>
}
```

#### `pdfService.ts`
**Description** : Service spécialisé pour les PDFs
**Fonctionnalités** :
- Génération de tickets
- Rapports personnalisés
- Templates dynamiques
- Optimisation des fichiers

### Statistics Services

#### `statisticsService.ts`
**Description** : Service de statistiques et analytics
**Fonctionnalités** :
- Calculs statistiques
- Agrégations de données
- Graphiques et métriques
- Rapports périodiques

**Méthodes** :
```typescript
class StatisticsService {
  // Métriques
  getWeighingStats(period: DateRange): Promise<WeighingStats>
  getProductStats(productId: string): Promise<ProductStats>
  getUserStats(userId: string): Promise<UserStats>
  
  // Graphiques
  getChartData(type: ChartType, params: ChartParams): Promise<ChartData>
  
  // Rapports
  generateReport(type: ReportType, params: ReportParams): Promise<Report>
}
```

### Settings Services

#### `settingsService.ts`
**Description** : Service de gestion des paramètres
**Fonctionnalités** :
- Paramètres utilisateur
- Paramètres système
- Configuration des sites
- Préférences d'application

**Méthodes** :
```typescript
class SettingsService {
  // Paramètres
  getSettings(): Promise<AppSettings>
  updateSettings(settings: Partial<AppSettings>): Promise<void>
  
  // Utilisateur
  getUserPreferences(): Promise<UserPreferences>
  updateUserPreferences(prefs: UserPreferences): Promise<void>
  
  // Site
  getSiteSettings(siteId: string): Promise<SiteSettings>
  updateSiteSettings(siteId: string, settings: SiteSettings): Promise<void>
}
```

## 🔧 Services Utilitaires

### Email Services

#### `emailService.ts`
**Description** : Service d'envoi d'emails
**Fonctionnalités** :
- Envoi d'emails transactionnels
- Templates d'emails
- Gestion des destinataires
- Suivi des envois

### Scale Agent Services

#### `scaleAgentService.ts`
**Description** : Service de communication avec les ponts bascule
**Fonctionnalités** :
- Communication série/USB
- Lecture des poids en temps réel
- Configuration des appareils
- Gestion des erreurs de communication

### Multi-tenant Services

#### `tenantService.ts`
**Description** : Service de gestion multi-tenant
**Fonctionnalités** :
- Gestion des tenants
- Isolation des données
- Configuration par tenant
- Migration des données

## 🎯 Patterns de Conception

### 1. Service Layer Pattern
```typescript
// Séparation des responsabilités
class DataService {
  constructor(
    private apiService: ApiService,
    private offlineStorage: OfflineStorageService
  ) {}
  
  async getData(): Promise<Data[]> {
    if (this.apiService.isOnline()) {
      return this.apiService.get('/data');
    } else {
      return this.offlineStorage.getData();
    }
  }
}
```

### 2. Repository Pattern
```typescript
// Abstraction de l'accès aux données
interface DataRepository {
  findAll(): Promise<Data[]>;
  findById(id: string): Promise<Data | null>;
  save(data: Data): Promise<Data>;
  delete(id: string): Promise<void>;
}

class ApiDataRepository implements DataRepository {
  // Implémentation API
}

class OfflineDataRepository implements DataRepository {
  // Implémentation offline
}
```

### 3. Observer Pattern
```typescript
// Notifications d'événements
class EventService {
  private listeners: Map<string, Function[]> = new Map();
  
  subscribe(event: string, callback: Function): void {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, []);
    }
    this.listeners.get(event)!.push(callback);
  }
  
  emit(event: string, data: any): void {
    const callbacks = this.listeners.get(event) || [];
    callbacks.forEach(callback => callback(data));
  }
}
```

## 🧪 Tests des Services

### Structure des Tests
```
services/
├── __tests__/
│   ├── api.test.ts
│   ├── offlineStorage.test.ts
│   └── syncService.test.ts
├── api.ts
└── offlineStorage.ts
```

### Exemple de Test
```typescript
import { OfflineStorageService } from '../offlineStorage';

describe('OfflineStorageService', () => {
  let service: OfflineStorageService;
  
  beforeEach(() => {
    service = new OfflineStorageService();
  });
  
  it('should save and retrieve data', async () => {
    await service.init();
    await service.saveReferenceData('test', [{ id: 1, name: 'test' }]);
    const data = await service.getReferenceData('test');
    expect(data).toEqual([{ id: 1, name: 'test' }]);
  });
});
```

## 🔒 Sécurité

### Validation des Données
```typescript
// Validation avec Zod
import { z } from 'zod';

const PeseeSchema = z.object({
  id: z.string(),
  poids: z.number().positive(),
  date: z.date(),
  vehicule: z.string()
});

// Utilisation dans le service
async createPesee(data: unknown): Promise<Pesée> {
  const validatedData = PeseeSchema.parse(data);
  return this.api.post('/pesees', validatedData);
}
```

### Gestion des Erreurs
```typescript
// Gestion centralisée des erreurs
class ErrorHandler {
  static handle(error: Error): void {
    if (error instanceof NetworkError) {
      // Gestion des erreurs réseau
    } else if (error instanceof ValidationError) {
      // Gestion des erreurs de validation
    } else {
      // Gestion des erreurs génériques
    }
  }
}
```

## 📊 Monitoring et Logs

### Logging des Services
```typescript
// Logger centralisé
class ServiceLogger {
  static log(service: string, action: string, data?: any): void {
    console.log(`[${service}] ${action}`, data);
    
    // Envoyer aux services de monitoring
    if (process.env.NODE_ENV === 'production') {
      this.sendToMonitoring(service, action, data);
    }
  }
}
```

### Métriques de Performance
```typescript
// Mesure des performances
class PerformanceMonitor {
  static measure<T>(name: string, fn: () => Promise<T>): Promise<T> {
    const start = performance.now();
    return fn().finally(() => {
      const duration = performance.now() - start;
      console.log(`${name} took ${duration}ms`);
    });
  }
}
```

---

*Cette documentation est maintenue à jour avec chaque modification des services.*
