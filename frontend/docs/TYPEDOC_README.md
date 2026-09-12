# 📚 TypeDoc - Documentation Automatique

## Vue d'ensemble

TypeDoc génère automatiquement la documentation de votre code TypeScript en analysant les types, interfaces, classes et fonctions exportées.

## 🚀 Utilisation

### Génération de la Documentation

```bash
# Générer la documentation
npm run docs:typedoc

# Générer et servir la documentation
npm run docs:typedoc:serve

# Générer en mode watch (regarde les changements)
npm run docs:typedoc:watch
```

### Accès à la Documentation

- **Fichiers statiques** : `docs/typedoc/index.html`
- **Serveur local** : `http://localhost:8080` (avec `--serve`)
- **Serveur de développement** : `npm run docs:serve` sur le port 3001

## ⚙️ Configuration

### Fichier de Configuration (`typedoc.json`)

```json
{
  "name": "Pesacore - Documentation",
  "out": "./docs/typedoc",
  "entryPointStrategy": "expand",
  "entryPoints": ["./src"],
  "exclude": [
    "**/*.test.ts",
    "**/*.test.tsx",
    "**/*.spec.ts",
    "**/*.spec.tsx",
    "**/__tests__/**",
    "**/node_modules/**"
  ],
  "theme": "default",
  "readme": "./docs/README.md",
  "includeVersion": true,
  "sort": ["source-order"],
  "skipErrorChecking": true,
  "excludeExternals": true,
  "excludePrivate": true,
  "excludeProtected": true,
  "excludeInternal": true
}
```

### Options Principales

- **`entryPointStrategy`** : `"expand"` pour analyser tous les fichiers
- **`entryPoints`** : Dossier source à analyser
- **`exclude`** : Fichiers à exclure de la documentation
- **`skipErrorChecking`** : Ignore les erreurs TypeScript
- **`excludePrivate`** : Exclut les membres privés
- **`excludeProtected`** : Exclut les membres protégés

## 📝 Documentation du Code

### Commentaires JSDoc

```typescript
/**
 * Service de gestion des pesées
 * @description Ce service gère toutes les opérations liées aux pesées
 * @author Équipe de développement
 * @since 1.0.0
 */
export class WeighingService {
  /**
   * Crée une nouvelle pesée
   * @param data - Données de la pesée
   * @returns Promise avec la pesée créée
   * @throws {Error} Si les données sont invalides
   * @example
   * ```typescript
   * const pesee = await weighingService.createPesee({
   *   vehicle_id: '123',
   *   product_id: '456',
   *   weights: { empty: 1000, loaded: 2500 }
   * });
   * ```
   */
  async createPesee(data: CreatePeseeData): Promise<Pesée> {
    // Implémentation
  }
}
```

### Interfaces et Types

```typescript
/**
 * Interface pour les données de création de pesée
 */
export interface CreatePeseeData {
  /** ID du véhicule */
  vehicle_id: string;
  /** ID du produit */
  product_id: string;
  /** Poids de la pesée */
  weights: {
    /** Poids à vide en kg */
    empty: number;
    /** Poids chargé en kg */
    loaded: number;
  };
  /** Notes optionnelles */
  notes?: string;
}
```

### Composants React

```typescript
/**
 * Props pour le composant OfflineIndicator
 */
export interface OfflineIndicatorProps {
  /** Classes CSS supplémentaires */
  className?: string;
  /** Afficher les détails */
  showDetails?: boolean;
  /** Callback de synchronisation */
  onSyncClick?: () => void;
}

/**
 * Composant d'indicateur de statut offline
 * @param props - Propriétés du composant
 * @returns Élément React
 */
export const OfflineIndicator: React.FC<OfflineIndicatorProps> = ({
  className = '',
  showDetails = false,
  onSyncClick
}) => {
  // Implémentation
};
```

## 🎨 Personnalisation

### Thèmes

TypeDoc supporte plusieurs thèmes :
- **`default`** : Thème par défaut
- **`minimal`** : Thème minimaliste
- **`gitbook`** : Style GitBook
- **Thèmes personnalisés** : Possibilité de créer ses propres thèmes

### CSS Personnalisé

```css
/* docs/typedoc/assets/custom.css */
:root {
  --color-primary: #3B82F6;
  --color-secondary: #6B7280;
  --font-family: 'Inter', sans-serif;
}

.tsd-page-title {
  color: var(--color-primary);
}

.tsd-navigation {
  font-family: var(--font-family);
}
```

## 📊 Structure Générée

```
docs/typedoc/
├── index.html              # Page d'accueil
├── modules.html            # Liste des modules
├── classes/                # Documentation des classes
├── interfaces/             # Documentation des interfaces
├── functions/              # Documentation des fonctions
├── types/                  # Documentation des types
├── variables/              # Documentation des variables
├── assets/                 # Ressources (CSS, JS, images)
└── media/                  # Médias
```

## 🔧 Intégration CI/CD

### GitHub Actions

```yaml
name: Generate Documentation

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  docs:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '18'
      - run: npm ci
      - run: npm run docs:typedoc
      - uses: actions/upload-artifact@v3
        with:
          name: documentation
          path: docs/typedoc
```

### Déploiement

```bash
# Déployer sur GitHub Pages
npm run docs:typedoc
git add docs/typedoc
git commit -m "Update documentation"
git push origin main
```

## 🐛 Résolution de Problèmes

### Erreurs Communes

1. **"Unable to find any entry points"**
   - Vérifier que `entryPoints` pointe vers le bon dossier
   - S'assurer que le dossier `src` existe

2. **"Type errors found"**
   - Ajouter `"skipErrorChecking": true` dans la config
   - Ou corriger les erreurs TypeScript

3. **"Missing type information"**
   - Vérifier que les types sont exportés
   - Ajouter des commentaires JSDoc

### Debug

```bash
# Mode verbose pour plus d'informations
npx typedoc --verbose

# Vérifier la configuration
npx typedoc --help
```

## 📚 Ressources

- **Documentation officielle** : https://typedoc.org/
- **Exemples** : https://github.com/TypeStrong/typedoc
- **Thèmes** : https://github.com/tgreyuk/typedoc-plugin-markdown
- **Plugins** : https://typedoc.org/guides/plugins/

---

*Cette documentation TypeDoc est générée automatiquement à chaque modification du code.*
