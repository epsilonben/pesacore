# 🎣 Documentation des Hooks

## Vue d'ensemble

Les hooks personnalisés de l'application Pont Bascule CCA encapsulent la logique réutilisable et fournissent une interface simple pour les composants React.

## 🔌 Hooks Principaux

### Offline Hooks

#### `useOffline`
**Description** : Hook principal pour la gestion du mode offline
**Retour** :
```typescript
interface UseOfflineReturn {
  isOnline: boolean;
  isOfflineMode: boolean;
  offlineData: OfflineDataState;
  setOfflineMode: (enabled: boolean) => Promise<void>;
  toggleOfflineMode: () => Promise<void>;
  refreshOfflineData: () => Promise<void>;
}
```

**Fonctionnalités** :
- Détection automatique de la connexion
- Gestion du mode offline manuel
- Synchronisation des données
- Mise à jour automatique du statut

**Utilisation** :
```tsx
import { useOffline } from '@/hooks/useOffline';

const MyComponent = () => {
  const { 
    isOnline, 
    isOfflineMode, 
    toggleOfflineMode,
    offlineData 
  } = useOffline();

  return (
    <div>
      <p>Statut: {isOnline ? 'En ligne' : 'Hors ligne'}</p>
      <p>Mode offline: {isOfflineMode ? 'Activé' : 'Désactivé'}</p>
      <p>Changements en attente: {offlineData.pendingChanges}</p>
      <button onClick={toggleOfflineMode}>
        {isOfflineMode ? 'Désactiver' : 'Activer'} le mode offline
      </button>
    </div>
  );
};
```

#### `useOfflineStatus`
**Description** : Hook pour obtenir le statut détaillé du mode offline
**Retour** :
```typescript
interface UseOfflineStatusReturn {
  statusMessage: string;
  statusColor: string;
  canSync: boolean;
  pendingChanges: number;
  lastSync: Date | null;
  syncStatus: 'idle' | 'syncing' | 'success' | 'error';
}
```

**Utilisation** :
```tsx
import { useOfflineStatus } from '@/hooks/useOffline';

const StatusComponent = () => {
  const { statusMessage, statusColor, canSync, pendingChanges } = useOfflineStatus();

  return (
    <div className={`p-4 rounded ${statusColor}`}>
      <p>{statusMessage}</p>
      {pendingChanges > 0 && (
        <p>{pendingChanges} changements en attente</p>
      )}
      {canSync && (
        <button onClick={() => handleSync()}>
          Synchroniser
        </button>
      )}
    </div>
  );
};
```

### Synchronisation Hooks

#### `useBackgroundSync`
**Description** : Hook pour la synchronisation en arrière-plan
**Retour** :
```typescript
interface UseBackgroundSyncReturn {
  status: BackgroundSyncStatus;
  start: () => void;
  stop: () => void;
  forceSync: () => Promise<SyncResult>;
  getPendingChangesCount: () => number;
  getDiagnostics: () => Promise<SyncDiagnostics>;
  cleanup: () => Promise<void>;
}
```

**Fonctionnalités** :
- Contrôle de la synchronisation automatique
- Monitoring du statut
- Synchronisation forcée
- Diagnostics et nettoyage

**Utilisation** :
```tsx
import { useBackgroundSync } from '@/hooks/useBackgroundSync';

const SyncComponent = () => {
  const { 
    status, 
    start, 
    stop, 
    forceSync,
    getPendingChangesCount 
  } = useBackgroundSync();

  const handleForceSync = async () => {
    try {
      const result = await forceSync();
      console.log('Synchronisation terminée:', result);
    } catch (error) {
      console.error('Erreur de synchronisation:', error);
    }
  };

  return (
    <div>
      <p>Statut: {status.isRunning ? 'Actif' : 'Inactif'}</p>
      <p>Changements en attente: {getPendingChangesCount()}</p>
      <button onClick={start}>Démarrer</button>
      <button onClick={stop}>Arrêter</button>
      <button onClick={handleForceSync}>Synchroniser maintenant</button>
    </div>
  );
};
```

### Authentication Hooks

#### `useAuth`
**Description** : Hook pour la gestion de l'authentification
**Retour** :
```typescript
interface UseAuthReturn {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (credentials: LoginCredentials) => Promise<void>;
  logout: () => Promise<void>;
  refreshToken: () => Promise<void>;
}
```

**Utilisation** :
```tsx
import { useAuth } from '@/hooks/useAuth';

const AuthComponent = () => {
  const { user, isAuthenticated, login, logout } = useAuth();

  if (!isAuthenticated) {
    return <LoginForm onLogin={login} />;
  }

  return (
    <div>
      <p>Bienvenue, {user?.name}!</p>
      <button onClick={logout}>Déconnexion</button>
    </div>
  );
};
```

### Permission Hooks

#### `usePermissions`
**Description** : Hook pour la gestion des permissions
**Retour** :
```typescript
interface UsePermissionsReturn {
  permissions: Permission[];
  hasPermission: (permission: string) => boolean;
  hasAnyPermission: (permissions: string[]) => boolean;
  hasAllPermissions: (permissions: string[]) => boolean;
  isLoading: boolean;
}
```

**Utilisation** :
```tsx
import { usePermissions } from '@/hooks/usePermissions';

const ProtectedComponent = () => {
  const { hasPermission } = usePermissions();

  if (!hasPermission('weighing.create')) {
    return <div>Accès refusé</div>;
  }

  return <WeighingForm />;
};
```

#### `usePermissionManagement`
**Description** : Hook pour la gestion avancée des permissions
**Retour** :
```typescript
interface UsePermissionManagementReturn {
  permissions: Permission[];
  roles: Role[];
  assignPermission: (userId: string, permission: string) => Promise<void>;
  revokePermission: (userId: string, permission: string) => Promise<void>;
  createRole: (role: CreateRoleData) => Promise<Role>;
  updateRole: (roleId: string, data: UpdateRoleData) => Promise<void>;
}
```

### PWA Hooks

#### `usePWA`
**Description** : Hook pour les fonctionnalités PWA
**Retour** :
```typescript
interface UsePWAReturn {
  isInstallable: boolean;
  isInstalled: boolean;
  install: () => Promise<void>;
  updateAvailable: boolean;
  update: () => Promise<void>;
}
```

**Utilisation** :
```tsx
import { usePWA } from '@/hooks/usePWA';

const PWAComponent = () => {
  const { isInstallable, install, updateAvailable, update } = usePWA();

  return (
    <div>
      {isInstallable && (
        <button onClick={install}>
          Installer l'application
        </button>
      )}
      {updateAvailable && (
        <button onClick={update}>
          Mettre à jour
        </button>
      )}
    </div>
  );
};
```

### Weighing Hooks

#### `useWeighingWorkflow`
**Description** : Hook pour le workflow de pesée
**Retour** :
```typescript
interface UseWeighingWorkflowReturn {
  currentStep: number;
  totalSteps: number;
  nextStep: () => void;
  previousStep: () => void;
  goToStep: (step: number) => void;
  canProceed: boolean;
  validateStep: (step: number) => boolean;
}
```

**Utilisation** :
```tsx
import { useWeighingWorkflow } from '@/hooks/useWeighingWorkflow';

const WeighingStepper = () => {
  const { 
    currentStep, 
    totalSteps, 
    nextStep, 
    previousStep,
    canProceed 
  } = useWeighingWorkflow();

  return (
    <div>
      <p>Étape {currentStep} sur {totalSteps}</p>
      <button onClick={previousStep} disabled={currentStep === 0}>
        Précédent
      </button>
      <button onClick={nextStep} disabled={!canProceed}>
        Suivant
      </button>
    </div>
  );
};
```

#### `useWeighingRefresh`
**Description** : Hook pour le rafraîchissement des données de pesée
**Retour** :
```typescript
interface UseWeighingRefreshReturn {
  refresh: () => Promise<void>;
  isLoading: boolean;
  lastRefresh: Date | null;
  autoRefresh: boolean;
  setAutoRefresh: (enabled: boolean) => void;
}
```

### Session Hooks

#### `useSessionManager`
**Description** : Hook pour la gestion des sessions
**Retour** :
```typescript
interface UseSessionManagerReturn {
  sessions: Session[];
  activeSession: Session | null;
  createSession: (data: CreateSessionData) => Promise<Session>;
  endSession: (sessionId: string) => Promise<void>;
  switchSession: (sessionId: string) => Promise<void>;
}
```

### Error Handling Hooks

#### `useErrorHandler`
**Description** : Hook pour la gestion centralisée des erreurs
**Retour** :
```typescript
interface UseErrorHandlerReturn {
  error: Error | null;
  clearError: () => void;
  handleError: (error: Error) => void;
  isError: boolean;
}
```

**Utilisation** :
```tsx
import { useErrorHandler } from '@/hooks/useErrorHandler';

const ErrorProneComponent = () => {
  const { error, clearError, handleError } = useErrorHandler();

  const handleAsyncOperation = async () => {
    try {
      await riskyOperation();
    } catch (err) {
      handleError(err);
    }
  };

  if (error) {
    return (
      <div className="error">
        <p>Erreur: {error.message}</p>
        <button onClick={clearError}>Fermer</button>
      </div>
    );
  }

  return <button onClick={handleAsyncOperation}>Opération risquée</button>;
};
```

### Success Message Hooks

#### `useSuccessMessage`
**Description** : Hook pour l'affichage des messages de succès
**Retour** :
```typescript
interface UseSuccessMessageReturn {
  showSuccess: (message: string) => void;
  successMessage: string | null;
  clearSuccess: () => void;
}
```

**Utilisation** :
```tsx
import { useSuccessMessage } from '@/hooks/useSuccessMessage';

const FormComponent = () => {
  const { showSuccess, successMessage, clearSuccess } = useSuccessMessage();

  const handleSubmit = async (data: FormData) => {
    try {
      await submitData(data);
      showSuccess('Données sauvegardées avec succès!');
    } catch (error) {
      // Gestion des erreurs
    }
  };

  return (
    <div>
      {successMessage && (
        <div className="success-message">
          {successMessage}
          <button onClick={clearSuccess}>×</button>
        </div>
      )}
      <form onSubmit={handleSubmit}>
        {/* Formulaire */}
      </form>
    </div>
  );
};
```

### Scale Agent Hooks

#### `useScaleAgent`
**Description** : Hook pour la communication avec les ponts bascule
**Retour** :
```typescript
interface UseScaleAgentReturn {
  isConnected: boolean;
  weight: number | null;
  connect: () => Promise<void>;
  disconnect: () => void;
  readWeight: () => Promise<number>;
  calibrate: () => Promise<void>;
}
```

**Utilisation** :
```tsx
import { useScaleAgent } from '@/hooks/useScaleAgent';

const ScaleComponent = () => {
  const { isConnected, weight, connect, readWeight } = useScaleAgent();

  return (
    <div>
      <p>Connexion: {isConnected ? 'Connecté' : 'Déconnecté'}</p>
      <p>Poids: {weight ? `${weight} kg` : 'N/A'}</p>
      <button onClick={connect} disabled={isConnected}>
        Connecter
      </button>
      <button onClick={readWeight} disabled={!isConnected}>
        Lire le poids
      </button>
    </div>
  );
};
```

### Contextual Data Hooks

#### `useContextualData`
**Description** : Hook pour les données contextuelles
**Retour** :
```typescript
interface UseContextualDataReturn {
  data: ContextualData | null;
  isLoading: boolean;
  refresh: () => Promise<void>;
  filter: (criteria: FilterCriteria) => void;
}
```

### Villes Hooks

#### `useVilles`
**Description** : Hook pour la gestion des villes
**Retour** :
```typescript
interface UseVillesReturn {
  villes: Ville[];
  isLoading: boolean;
  searchVilles: (query: string) => Promise<Ville[]>;
  addVille: (ville: CreateVilleData) => Promise<Ville>;
  updateVille: (id: string, data: UpdateVilleData) => Promise<Ville>;
}
```

## 🎯 Patterns de Conception

### 1. Custom Hook Pattern
```tsx
// Encapsulation de la logique réutilisable
const useCustomHook = (initialValue: any) => {
  const [value, setValue] = useState(initialValue);
  
  const updateValue = useCallback((newValue: any) => {
    setValue(newValue);
  }, []);
  
  return { value, updateValue };
};
```

### 2. Effect Cleanup Pattern
```tsx
// Nettoyage des effets
const useInterval = (callback: () => void, delay: number) => {
  useEffect(() => {
    const interval = setInterval(callback, delay);
    return () => clearInterval(interval);
  }, [callback, delay]);
};
```

### 3. Dependency Array Pattern
```tsx
// Gestion des dépendances
const useApiData = (endpoint: string) => {
  const [data, setData] = useState(null);
  
  useEffect(() => {
    fetchData(endpoint).then(setData);
  }, [endpoint]); // Dépendance claire
  
  return data;
};
```

## 🧪 Tests des Hooks

### Structure des Tests
```
hooks/
├── __tests__/
│   ├── useOffline.test.ts
│   ├── useAuth.test.ts
│   └── usePermissions.test.ts
├── useOffline.ts
└── useAuth.ts
```

### Exemple de Test
```typescript
import { renderHook, act } from '@testing-library/react';
import { useOffline } from '../useOffline';

describe('useOffline', () => {
  it('should toggle offline mode', async () => {
    const { result } = renderHook(() => useOffline());
    
    expect(result.current.isOfflineMode).toBe(false);
    
    await act(async () => {
      await result.current.toggleOfflineMode();
    });
    
    expect(result.current.isOfflineMode).toBe(true);
  });
});
```

## 🔧 Bonnes Pratiques

### 1. Naming Convention
```tsx
// Préfixe 'use' obligatoire
const useCustomHook = () => {
  // ...
};
```

### 2. Return Object
```tsx
// Retourner un objet plutôt qu'un tableau
const useCustomHook = () => {
  return {
    value,
    setValue,
    isLoading
  };
};
```

### 3. Memoization
```tsx
// Utiliser useCallback pour les fonctions
const useCustomHook = () => {
  const handleClick = useCallback(() => {
    // ...
  }, []);
  
  return { handleClick };
};
```

### 4. Error Handling
```tsx
// Gestion des erreurs dans les hooks
const useApiHook = () => {
  const [error, setError] = useState<Error | null>(null);
  
  const fetchData = useCallback(async () => {
    try {
      // ...
    } catch (err) {
      setError(err as Error);
    }
  }, []);
  
  return { error, fetchData };
};
```

---

*Cette documentation est maintenue à jour avec chaque modification des hooks.*
