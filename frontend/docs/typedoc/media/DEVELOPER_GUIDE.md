# 🚀 Guide Développeur

## Vue d'ensemble

Ce guide s'adresse aux développeurs qui souhaitent contribuer au projet Pont Bascule CCA ou comprendre son architecture technique.

## 🛠️ Configuration de l'Environnement

### Prérequis

#### Outils Requis
- **Node.js** 18+ (LTS recommandé)
- **npm** 9+ ou **yarn** 1.22+
- **Git** 2.30+
- **VS Code** (recommandé) avec extensions :
  - ES7+ React/Redux/React-Native snippets
  - TypeScript Importer
  - Tailwind CSS IntelliSense
  - Prettier - Code formatter
  - ESLint

#### Navigateurs Supportés
- **Chrome** 90+
- **Firefox** 88+
- **Safari** 14+
- **Edge** 90+

### Installation

#### 1. Cloner le Repository
```bash
git clone <repository-url>
cd pont-bascule/frontend
```

#### 2. Installer les Dépendances
```bash
npm install
# ou
yarn install
```

#### 3. Configuration de l'Environnement
```bash
# Copier le fichier d'exemple
cp env.example .env

# Éditer les variables d'environnement
# .env
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_APP_NAME=Pont Bascule CCA
VITE_APP_VERSION=1.0.0
VITE_DEBUG=true
VITE_PWA_ENABLED=true
VITE_OFFLINE_ENABLED=true
```

#### 4. Démarrer le Serveur de Développement
```bash
npm run dev
# ou
yarn dev
```

L'application sera accessible sur `http://localhost:5173`

### Configuration Backend

#### API Backend
Assurez-vous que le backend est démarré sur `http://localhost:8000`

#### Base de Données
- **PostgreSQL** 13+
- **Redis** 6+ (pour les sessions)

## 🏗️ Architecture du Projet

### Structure des Dossiers

```
frontend/
├── public/                 # Fichiers statiques
├── src/
│   ├── components/         # Composants React
│   ├── pages/             # Pages de l'application
│   ├── hooks/             # Hooks personnalisés
│   ├── services/          # Services métier
│   ├── contexts/          # Contextes React
│   ├── types/             # Définitions TypeScript
│   ├── utils/             # Utilitaires
│   ├── config/            # Configuration
│   └── assets/            # Ressources (images, etc.)
├── docs/                  # Documentation
├── scripts/               # Scripts de build
└── tests/                 # Tests
```

### Technologies Utilisées

#### Core Framework
- **React** 19.1.1 - Framework UI
- **TypeScript** 5.0+ - Typage statique
- **Vite** 5.0+ - Build tool et dev server

#### UI/UX
- **Tailwind CSS** 3.0+ - Framework CSS
- **Headless UI** 2.0+ - Composants accessibles
- **Heroicons** 2.0+ - Icônes SVG

#### State Management
- **React Context API** - État global
- **React Hook Form** 7.0+ - Gestion des formulaires
- **Zod** 3.0+ - Validation de schémas

#### PWA & Offline
- **Vite PWA Plugin** - Configuration PWA
- **Workbox** - Service Worker
- **IndexedDB** - Stockage local

#### HTTP & API
- **Axios** 1.0+ - Client HTTP
- **React Router** 7.0+ - Navigation

## 🔧 Scripts de Développement

### Scripts Disponibles

```json
{
  "scripts": {
    "dev": "vite",                    // Serveur de développement
    "build": "tsc && vite build",     // Build de production
    "build:pwa": "vite build --mode production", // Build PWA
    "preview": "vite preview",         // Preview du build
    "lint": "eslint . --ext ts,tsx",  // Linting
    "lint:fix": "eslint . --ext ts,tsx --fix", // Fix automatique
    "type-check": "tsc --noEmit",     // Vérification TypeScript
    "format": "prettier --write",      // Formatage du code
    "format:check": "prettier --check", // Vérification formatage
    "pwa:generate-icons": "node scripts/generate-pwa-icons.js" // Génération icônes PWA
  }
}
```

### Workflow de Développement

#### 1. Développement Local
```bash
# Démarrer le serveur de dev
npm run dev

# Dans un autre terminal, linter en continu
npm run lint:fix

# Vérification TypeScript
npm run type-check
```

#### 2. Tests et Validation
```bash
# Tests unitaires
npm test

# Tests E2E
npm run test:e2e

# Coverage
npm run test:coverage
```

#### 3. Build et Déploiement
```bash
# Build de production
npm run build

# Build PWA
npm run build:pwa

# Preview du build
npm run preview
```

## 📝 Standards de Code

### Conventions de Nommage

#### Composants
```tsx
// PascalCase pour les composants
const MyComponent = () => {
  // ...
};

// PascalCase pour les interfaces
interface ComponentProps {
  title: string;
  onClick: () => void;
}
```

#### Hooks
```tsx
// camelCase avec préfixe 'use'
const useCustomHook = () => {
  // ...
};

// camelCase pour les retours
const { isLoading, data, error } = useCustomHook();
```

#### Services
```tsx
// camelCase pour les classes
class ApiService {
  // ...
}

// camelCase pour les instances
const apiService = new ApiService();
```

### Structure des Composants

#### Template Standard
```tsx
import React from 'react';
import { ComponentProps } from './types';

interface MyComponentProps {
  title: string;
  children?: React.ReactNode;
  className?: string;
}

const MyComponent: React.FC<MyComponentProps> = ({
  title,
  children,
  className = ''
}) => {
  return (
    <div className={`my-component ${className}`}>
      <h2>{title}</h2>
      {children}
    </div>
  );
};

export default MyComponent;
```

#### Hooks Template
```tsx
import { useState, useEffect, useCallback } from 'react';

interface UseCustomHookReturn {
  data: any;
  isLoading: boolean;
  error: Error | null;
  refetch: () => void;
}

export const useCustomHook = (): UseCustomHookReturn => {
  const [data, setData] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  const refetch = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    
    try {
      // Logique de fetch
      const result = await fetchData();
      setData(result);
    } catch (err) {
      setError(err as Error);
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    refetch();
  }, [refetch]);

  return {
    data,
    isLoading,
    error,
    refetch
  };
};
```

### Gestion des Erreurs

#### Error Boundaries
```tsx
import React, { Component, ErrorInfo, ReactNode } from 'react';

interface Props {
  children: ReactNode;
}

interface State {
  hasError: boolean;
  error?: Error;
}

class ErrorBoundary extends Component<Props, State> {
  constructor(props: Props) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    console.error('ErrorBoundary caught an error:', error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="error-boundary">
          <h2>Quelque chose s'est mal passé</h2>
          <details>
            {this.state.error?.message}
          </details>
        </div>
      );
    }

    return this.props.children;
  }
}
```

#### Gestion des Erreurs Async
```tsx
const handleAsyncOperation = async () => {
  try {
    setIsLoading(true);
    const result = await riskyOperation();
    setData(result);
  } catch (error) {
    console.error('Operation failed:', error);
    setError(error as Error);
  } finally {
    setIsLoading(false);
  }
};
```

## 🧪 Tests

### Configuration des Tests

#### Jest + React Testing Library
```json
// jest.config.js
module.exports = {
  testEnvironment: 'jsdom',
  setupFilesAfterEnv: ['<rootDir>/src/test/setup.ts'],
  moduleNameMapping: {
    '^@/(.*)$': '<rootDir>/src/$1'
  },
  collectCoverageFrom: [
    'src/**/*.{ts,tsx}',
    '!src/**/*.d.ts',
    '!src/main.tsx'
  ]
};
```

#### Exemple de Test
```tsx
import { render, screen, fireEvent } from '@testing-library/react';
import { OfflineIndicator } from '../OfflineIndicator';

describe('OfflineIndicator', () => {
  it('should display offline status when offline', () => {
    render(<OfflineIndicator showDetails={true} />);
    expect(screen.getByText('Hors Ligne')).toBeInTheDocument();
  });

  it('should call onSyncClick when sync button is clicked', () => {
    const mockSyncClick = jest.fn();
    render(<OfflineIndicator onSyncClick={mockSyncClick} />);
    
    fireEvent.click(screen.getByRole('button', { name: /synchroniser/i }));
    expect(mockSyncClick).toHaveBeenCalledTimes(1);
  });
});
```

### Tests E2E avec Playwright

#### Configuration
```typescript
// playwright.config.ts
import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './tests/e2e',
  use: {
    baseURL: 'http://localhost:5173',
    headless: false,
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'firefox', use: { ...devices['Desktop Firefox'] } },
  ],
});
```

#### Exemple de Test E2E
```typescript
import { test, expect } from '@playwright/test';

test('should create a new weighing', async ({ page }) => {
  await page.goto('/');
  
  // Login
  await page.fill('[data-testid="username"]', 'testuser');
  await page.fill('[data-testid="password"]', 'password');
  await page.click('[data-testid="login-button"]');
  
  // Navigate to new weighing
  await page.click('[data-testid="new-weighing"]');
  
  // Fill form
  await page.fill('[data-testid="vehicle-plate"]', 'AB-123-CD');
  await page.selectOption('[data-testid="product"]', 'wheat');
  
  // Submit
  await page.click('[data-testid="submit-weighing"]');
  
  // Verify success
  await expect(page.locator('[data-testid="success-message"]')).toBeVisible();
});
```

## 🔌 Intégration des Services

### Service API

#### Configuration Axios
```typescript
// services/api.ts
import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  timeout: 30000,
});

// Interceptor pour l'authentification
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('authToken');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Interceptor pour la gestion des erreurs
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Rediriger vers login
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);
```

### Service Offline

#### Configuration IndexedDB
```typescript
// services/offlineStorage.ts
export class OfflineStorageService {
  private dbName = 'PontBasculeOffline';
  private version = 1;

  async init(): Promise<void> {
    return new Promise((resolve, reject) => {
      const request = indexedDB.open(this.dbName, this.version);
      
      request.onerror = () => reject(request.error);
      request.onsuccess = () => {
        this.db = request.result;
        resolve();
      };
      
      request.onupgradeneeded = (event) => {
        const db = (event.target as IDBOpenDBRequest).result;
        
        // Créer les object stores
        if (!db.objectStoreNames.contains('pesees')) {
          db.createObjectStore('pesees', { keyPath: 'id' });
        }
        
        if (!db.objectStoreNames.contains('sync_queue')) {
          db.createObjectStore('sync_queue', { keyPath: 'id' });
        }
      };
    });
  }
}
```

## 🚀 Déploiement

### Build de Production

#### Configuration Vite
```typescript
// vite.config.ts
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { VitePWA } from 'vite-plugin-pwa';

export default defineConfig({
  plugins: [
    react(),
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
  ],
  build: {
    outDir: 'dist',
    sourcemap: false,
    minify: 'terser',
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ['react', 'react-dom'],
          router: ['react-router-dom'],
          ui: ['@headlessui/react', '@heroicons/react']
        }
      }
    }
  }
});
```

### Déploiement Docker

#### Dockerfile
```dockerfile
# Dockerfile
FROM node:18-alpine as builder

WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production

COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

#### Docker Compose
```yaml
# docker-compose.yml
version: '3.8'

services:
  frontend:
    build: .
    ports:
      - "80:80"
    environment:
      - VITE_API_BASE_URL=http://backend:8000/api/v1
    depends_on:
      - backend

  backend:
    image: pont-bascule-backend:latest
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/pontbascule
    depends_on:
      - db

  db:
    image: postgres:13
    environment:
      - POSTGRES_DB=pontbascule
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

### CI/CD Pipeline

#### GitHub Actions
```yaml
# .github/workflows/deploy.yml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '18'
      - run: npm ci
      - run: npm run lint
      - run: npm run type-check
      - run: npm test

  build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '18'
      - run: npm ci
      - run: npm run build
      - uses: actions/upload-artifact@v3
        with:
          name: dist
          path: dist

  deploy:
    needs: build
    runs-on: ubuntu-latest
    steps:
      - uses: actions/download-artifact@v3
        with:
          name: dist
      - name: Deploy to production
        run: |
          # Script de déploiement
          echo "Deploying to production..."
```

## 🔍 Debugging et Monitoring

### Outils de Debug

#### React Developer Tools
- **Extension Chrome/Firefox** : React DevTools
- **Profiling** : Performance des composants
- **State inspection** : État des contextes

#### Redux DevTools (si utilisé)
- **Time travel debugging**
- **Action replay**
- **State diff**

### Logging

#### Configuration du Logging
```typescript
// utils/logger.ts
enum LogLevel {
  DEBUG = 0,
  INFO = 1,
  WARN = 2,
  ERROR = 3
}

class Logger {
  private level: LogLevel;

  constructor(level: LogLevel = LogLevel.INFO) {
    this.level = level;
  }

  debug(message: string, ...args: any[]) {
    if (this.level <= LogLevel.DEBUG) {
      console.debug(`[DEBUG] ${message}`, ...args);
    }
  }

  info(message: string, ...args: any[]) {
    if (this.level <= LogLevel.INFO) {
      console.info(`[INFO] ${message}`, ...args);
    }
  }

  warn(message: string, ...args: any[]) {
    if (this.level <= LogLevel.WARN) {
      console.warn(`[WARN] ${message}`, ...args);
    }
  }

  error(message: string, ...args: any[]) {
    if (this.level <= LogLevel.ERROR) {
      console.error(`[ERROR] ${message}`, ...args);
    }
  }
}

export const logger = new Logger(
  import.meta.env.DEV ? LogLevel.DEBUG : LogLevel.INFO
);
```

### Monitoring de Performance

#### Web Vitals
```typescript
// utils/performance.ts
import { getCLS, getFID, getFCP, getLCP, getTTFB } from 'web-vitals';

function sendToAnalytics(metric: any) {
  // Envoyer aux services de monitoring
  console.log('Web Vital:', metric);
}

getCLS(sendToAnalytics);
getFID(sendToAnalytics);
getFCP(sendToAnalytics);
getLCP(sendToAnalytics);
getTTFB(sendToAnalytics);
```

## 📚 Ressources et Documentation

### Documentation Externe
- **React** : https://react.dev/
- **TypeScript** : https://www.typescriptlang.org/
- **Vite** : https://vitejs.dev/
- **Tailwind CSS** : https://tailwindcss.com/
- **PWA** : https://web.dev/progressive-web-apps/

### Outils de Développement
- **VS Code Extensions** : Liste des extensions recommandées
- **Chrome DevTools** : Guide d'utilisation
- **Lighthouse** : Audit de performance PWA

### Communauté
- **Discord** : Canal de discussion développeurs
- **GitHub Issues** : Signalement de bugs
- **Wiki** : Documentation collaborative

---

*Ce guide est maintenu à jour avec chaque modification de l'architecture ou des outils de développement.*
