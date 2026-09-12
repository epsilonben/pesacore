# Dépendances Requises pour le Module Utilisateur

## 📦 Packages Principaux

### Validation et Formulaires
```bash
npm install zod @hookform/resolvers react-hook-form
```

### UI Components
```bash
npm install @headlessui/react @headlessui/tailwindcss
```

### Gestion des Dates
```bash
npm install date-fns
```

### Utilitaires CSS
```bash
npm install clsx tailwind-merge
```

### Icônes
```bash
npm install lucide-react
```

## 🔧 Configuration Tailwind

### Ajouter dans `tailwind.config.js`
```javascript
module.exports = {
  content: [
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#fef7ed',
          100: '#fdedd4',
          200: '#fbd7a8',
          300: '#f8bb71',
          400: '#f59538',
          500: '#f2750c',
          600: '#e35a07',
          700: '#bc4209',
          800: '#95350e',
          900: '#782e0f',
        }
      }
    },
  },
  plugins: [
    require('@headlessui/tailwindcss'),
  ],
}
```

### Ajouter dans `src/index.css`
```css
@tailwind base;
@tailwind components;
@tailwind utilities;

/* Variables CSS personnalisées */
:root {
  --color-primary: #f2750c;
  --color-primary-hover: #e35a07;
}

/* Classes utilitaires personnalisées */
@layer components {
  .custom-form-field {
    @apply block w-full rounded-lg border px-3 py-2 text-sm focus:ring-2 focus:ring-primary/40 focus:border-primary;
  }
  
  .custom-select {
    @apply block w-full rounded-lg border px-3 py-2 text-sm focus:ring-2 focus:ring-primary/40 focus:border-primary;
  }
  
  .custom-textarea {
    @apply block w-full rounded-lg border px-3 py-2 text-sm focus:ring-2 focus:ring-primary/40 focus:border-primary;
  }
}
```

## 📱 Configuration PWA

### Créer `public/manifest.json`
```json
{
  "name": "Gestion Multi-Sites",
  "short_name": "MultiSites",
  "description": "Application de gestion multi-sites et multi-tenants",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#ffffff",
  "theme_color": "#f2750c",
  "icons": [
    {
      "src": "/icon-192.png",
      "sizes": "192x192",
      "type": "image/png"
    },
    {
      "src": "/icon-512.png",
      "sizes": "512x512",
      "type": "image/png"
    }
  ]
}
```

### Ajouter dans `index.html`
```html
<link rel="manifest" href="/manifest.json" />
<meta name="theme-color" content="#f2750c" />
```

## 🔒 Configuration Sécurité

### Variables d'Environnement
```bash
# .env.local
VITE_API_BASE_URL=https://api.local.ci/api/v1
VITE_JWT_SECRET=your-secret-key
VITE_2FA_ISSUER=MultiSites
VITE_ACTIVATION_TTL=86400
```

### Headers de Sécurité
```typescript
// Dans votre service API
const headers = {
  'Content-Security-Policy': "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline';",
  'X-Frame-Options': 'DENY',
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'strict-origin-when-cross-origin'
};
```

## 🧪 Configuration Tests

### Jest Configuration
```javascript
// jest.config.js
module.exports = {
  testEnvironment: 'jsdom',
  setupFilesAfterEnv: ['<rootDir>/src/setupTests.ts'],
  moduleNameMapping: {
    '^@/(.*)$': '<rootDir>/src/$1',
  },
  collectCoverageFrom: [
    'src/**/*.{js,jsx,ts,tsx}',
    '!src/**/*.d.ts',
  ],
};
```

### Testing Library
```bash
npm install --save-dev @testing-library/react @testing-library/jest-dom @testing-library/user-event
```

## 📊 Configuration Monitoring

### Logging
```typescript
// utils/logger.ts
export const logger = {
  info: (message: string, data?: any) => {
    console.log(`[INFO] ${message}`, data);
  },
  error: (message: string, error?: any) => {
    console.error(`[ERROR] ${message}`, error);
  },
  warn: (message: string, data?: any) => {
    console.warn(`[WARN] ${message}`, data);
  }
};
```

### Métriques
```typescript
// utils/metrics.ts
export const trackEvent = (eventName: string, properties?: Record<string, any>) => {
  // Intégration avec votre service d'analytics
  console.log(`[METRIC] ${eventName}`, properties);
};
```

## 🚀 Scripts de Démarrage

### Ajouter dans `package.json`
```json
{
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview",
    "test": "jest",
    "test:watch": "jest --watch",
    "test:coverage": "jest --coverage",
    "lint": "eslint src --ext ts,tsx --report-unused-disable-directives --max-warnings 0",
    "lint:fix": "eslint src --ext ts,tsx --fix"
  }
}
```

## 📋 Checklist d'Installation

- [ ] Installer toutes les dépendances npm
- [ ] Configurer Tailwind CSS
- [ ] Configurer les variables d'environnement
- [ ] Créer le manifeste PWA
- [ ] Configurer Jest pour les tests
- [ ] Vérifier la configuration de sécurité
- [ ] Tester l'installation avec `npm run dev`

## 🔍 Vérification

Après installation, vérifiez que :

1. **L'application démarre** : `npm run dev`
2. **Les composants se chargent** : Vérifiez la console pour les erreurs
3. **Les styles s'appliquent** : Vérifiez que Tailwind fonctionne
4. **Les tests passent** : `npm test`
5. **Le build fonctionne** : `npm run build`

## 🆘 Dépannage

### Erreurs Courantes

**Module not found** : Vérifiez que toutes les dépendances sont installées
```bash
rm -rf node_modules package-lock.json
npm install
```

**Styles Tailwind manquants** : Vérifiez la configuration
```bash
npx tailwindcss init
```

**Erreurs TypeScript** : Vérifiez les types
```bash
npm install --save-dev @types/react @types/react-dom
```

---

**Note** : Ces dépendances sont optimisées pour React 18+ et Vite. Adaptez selon votre version si nécessaire.
