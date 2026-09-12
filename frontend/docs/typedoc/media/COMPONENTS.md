# 🎨 Documentation des Composants

## Vue d'ensemble

Cette documentation couvre tous les composants React de l'application Pont Bascule CCA, organisés par catégorie et fonctionnalité.

## 📋 Composants Principaux

### Layout Components

#### `Layout.tsx`
**Description** : Composant de layout principal de l'application
**Props** :
```typescript
interface LayoutProps {
  children: React.ReactNode;
}
```
**Fonctionnalités** :
- Navigation principale avec permissions
- Header avec sélecteur de site
- Sidebar avec menu de navigation
- Footer avec informations système
- Gestion des notifications
- Indicateur de statut de connexion

**Utilisation** :
```tsx
<Layout>
  <YourPageContent />
</Layout>
```

#### `Sidebar.tsx`
**Description** : Barre latérale de navigation
**Fonctionnalités** :
- Menu de navigation principal
- Filtrage par permissions
- Indicateurs de statut
- Responsive design

### Offline Components

#### `OfflineIndicator.tsx`
**Description** : Indicateur de statut offline/online avec gestion de synchronisation
**Props** :
```typescript
interface OfflineIndicatorProps {
  className?: string;
  showDetails?: boolean;
  onSyncClick?: () => void;
}
```
**Fonctionnalités** :
- Affichage du statut de connexion
- Compteur de changements en attente
- Bouton de synchronisation manuelle
- Mode offline manuel
- Détails de synchronisation

**Utilisation** :
```tsx
<OfflineIndicator 
  showDetails={true}
  onSyncClick={() => handleSync()}
/>
```

#### `SyncModal.tsx`
**Description** : Modal de synchronisation des données
**Props** :
```typescript
interface SyncModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSyncComplete?: () => void;
}
```
**Fonctionnalités** :
- Interface de synchronisation
- Progression en temps réel
- Gestion des erreurs
- Confirmation de synchronisation

**Utilisation** :
```tsx
<SyncModal 
  isOpen={isSyncModalOpen}
  onClose={() => setIsSyncModalOpen(false)}
  onSyncComplete={() => handleSyncComplete()}
/>
```

### Connection Components

#### `ConnectionStatusBadge.tsx`
**Description** : Badge de statut de connexion dans le header
**Fonctionnalités** :
- Indicateur visuel de connexion
- Bouton de vérification forcée
- Tooltip informatif
- Mise à jour automatique

#### `ConnectionDebug.tsx`
**Description** : Composant de debug pour la connexion (développement)
**Fonctionnalités** :
- Affichage détaillé du statut
- Informations de debug
- Interface pliable
- Bouton de fermeture

### Weighing Components

#### `WeighingInterface.tsx`
**Description** : Interface principale de pesée
**Fonctionnalités** :
- Capture de poids en temps réel
- Validation des données
- Gestion des erreurs
- Interface utilisateur intuitive

#### `WeighingForm.tsx`
**Description** : Formulaire de création/modification de pesée
**Fonctionnalités** :
- Champs de saisie validés
- Sélection de véhicules
- Gestion des produits
- Sauvegarde automatique

#### `WeighingStepper.tsx`
**Description** : Composant stepper pour le processus de pesée
**Fonctionnalités** :
- Étapes guidées
- Navigation entre étapes
- Validation par étape
- Sauvegarde progressive

### Data Display Components

#### `PeseeDetails.tsx`
**Description** : Affichage détaillé d'une pesée
**Fonctionnalités** :
- Informations complètes
- Actions disponibles
- Formatage des données
- Responsive design

#### `WeighingInfoCard.tsx`
**Description** : Carte d'information de pesée
**Fonctionnalités** :
- Résumé des données
- Actions rapides
- Statut visuel
- Design moderne

### Form Components

#### `SearchableSelect.tsx`
**Description** : Composant de sélection avec recherche
**Props** :
```typescript
interface SearchableSelectProps {
  options: Array<{value: string, label: string}>;
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  disabled?: boolean;
}
```
**Fonctionnalités** :
- Recherche en temps réel
- Filtrage des options
- Sélection multiple
- Validation

**Utilisation** :
```tsx
<SearchableSelect
  options={vehicleOptions}
  value={selectedVehicle}
  onChange={setSelectedVehicle}
  placeholder="Sélectionner un véhicule"
/>
```

#### `DatePicker.tsx`
**Description** : Sélecteur de date personnalisé
**Fonctionnalités** :
- Interface intuitive
- Validation des dates
- Formatage localisé
- Raccourcis de date

### Modal Components

#### `Modal.tsx`
**Description** : Composant modal réutilisable
**Props** :
```typescript
interface ModalProps {
  isOpen: boolean;
  onClose: () => void;
  title?: string;
  children: React.ReactNode;
  size?: 'sm' | 'md' | 'lg' | 'xl';
}
```
**Fonctionnalités** :
- Tailles configurables
- Fermeture par overlay
- Gestion du focus
- Animation d'ouverture/fermeture

**Utilisation** :
```tsx
<Modal
  isOpen={isModalOpen}
  onClose={() => setIsModalOpen(false)}
  title="Titre du modal"
  size="lg"
>
  <ModalContent />
</Modal>
```

### Table Components

#### `Table.tsx`
**Description** : Composant de tableau réutilisable
**Props** :
```typescript
interface TableProps {
  data: any[];
  columns: Column[];
  onRowClick?: (row: any) => void;
  loading?: boolean;
  emptyMessage?: string;
}
```
**Fonctionnalités** :
- Tri par colonnes
- Pagination
- Recherche globale
- Actions sur les lignes

### Status Components

#### `StatusBadge.tsx`
**Description** : Badge de statut avec couleurs
**Props** :
```typescript
interface StatusBadgeProps {
  status: 'success' | 'warning' | 'error' | 'info';
  children: React.ReactNode;
}
```
**Fonctionnalités** :
- Couleurs prédéfinies
- Icônes associées
- Tailles variables
- Accessibilité

### Loading Components

#### `LoadingSpinner.tsx`
**Description** : Indicateur de chargement
**Props** :
```typescript
interface LoadingSpinnerProps {
  size?: 'sm' | 'md' | 'lg';
  text?: string;
  fullScreen?: boolean;
}
```
**Fonctionnalités** :
- Tailles configurables
- Texte optionnel
- Mode plein écran
- Animation fluide

## 🔧 Composants Spécialisés

### Administration Components

#### `CreateUser.tsx`
**Description** : Formulaire de création d'utilisateur
**Fonctionnalités** :
- Validation des données
- Attribution de permissions
- Gestion des erreurs
- Confirmation de création

#### `UserDetail.tsx`
**Description** : Détails et édition d'utilisateur
**Fonctionnalités** :
- Affichage des informations
- Édition en place
- Historique des actions
- Gestion des permissions

### Export Components

#### `PDFExport.tsx`
**Description** : Export PDF des données
**Fonctionnalités** :
- Génération de PDF
- Templates personnalisables
- Options d'export
- Prévisualisation

#### `ExcelExport.tsx`
**Description** : Export Excel des données
**Fonctionnalités** :
- Génération de fichiers Excel
- Formatage des données
- Feuilles multiples
- Options d'export

### Statistics Components

#### `StatisticsChart.tsx`
**Description** : Graphiques statistiques
**Fonctionnalités** :
- Types de graphiques multiples
- Données en temps réel
- Interactions utilisateur
- Export d'images

## 🎨 Design System

### Couleurs
```css
/* Couleurs principales */
--primary: #3B82F6;
--secondary: #6B7280;
--success: #10B981;
--warning: #F59E0B;
--error: #EF4444;
--info: #06B6D4;
```

### Typographie
```css
/* Tailles de police */
--text-xs: 0.75rem;
--text-sm: 0.875rem;
--text-base: 1rem;
--text-lg: 1.125rem;
--text-xl: 1.25rem;
```

### Espacement
```css
/* Espacements */
--space-1: 0.25rem;
--space-2: 0.5rem;
--space-3: 0.75rem;
--space-4: 1rem;
--space-6: 1.5rem;
--space-8: 2rem;
```

## 📱 Responsive Design

### Breakpoints
```css
/* Breakpoints Tailwind */
sm: 640px;
md: 768px;
lg: 1024px;
xl: 1280px;
2xl: 1536px;
```

### Classes Responsive
```tsx
// Exemple d'utilisation
<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3">
  <Component />
</div>
```

## ♿ Accessibilité

### Standards WCAG
- **Contraste** : Ratio minimum 4.5:1
- **Navigation** : Support clavier complet
- **Screen Readers** : Labels et descriptions
- **Focus** : Indicateurs visuels clairs

### Implémentation
```tsx
// Exemple de composant accessible
<button
  aria-label="Synchroniser les données"
  aria-describedby="sync-description"
  onClick={handleSync}
>
  <SyncIcon />
</button>
```

## 🧪 Tests

### Structure des Tests
```
components/
├── __tests__/
│   ├── ComponentName.test.tsx
│   ├── ComponentName.test.ts
│   └── fixtures/
└── ComponentName.tsx
```

### Exemple de Test
```tsx
import { render, screen, fireEvent } from '@testing-library/react';
import { OfflineIndicator } from '../OfflineIndicator';

describe('OfflineIndicator', () => {
  it('affiche le statut offline', () => {
    render(<OfflineIndicator showDetails={true} />);
    expect(screen.getByText('Hors Ligne')).toBeInTheDocument();
  });
});
```

## 📚 Bonnes Pratiques

### 1. Props Interface
```tsx
// Toujours définir une interface pour les props
interface ComponentProps {
  title: string;
  optional?: boolean;
  children?: React.ReactNode;
}
```

### 2. Default Props
```tsx
// Utiliser des valeurs par défaut
const Component: React.FC<ComponentProps> = ({ 
  title, 
  optional = false,
  children 
}) => {
  // ...
};
```

### 3. Error Boundaries
```tsx
// Encapsuler les composants critiques
<ErrorBoundary>
  <CriticalComponent />
</ErrorBoundary>
```

### 4. Performance
```tsx
// Utiliser React.memo pour les composants coûteux
const ExpensiveComponent = React.memo(({ data }) => {
  // ...
});
```

---

*Cette documentation est maintenue à jour avec chaque modification des composants.*
