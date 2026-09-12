# Composants de Gestion des Logos

Ce dossier contient deux composants réutilisables pour la gestion des logos dans l'application.

## 🖼️ LogoUpload

Composant pour uploader et prévisualiser des logos avec support du drag & drop.

### Props

```typescript
interface LogoUploadProps {
  currentLogo?: string | null;        // URL du logo actuel
  onLogoChange: (file: File | null, logoUrl?: string) => void;  // Callback lors du changement
  size?: 'sm' | 'md' | 'lg';         // Taille du composant (défaut: 'md')
  className?: string;                 // Classes CSS additionnelles
  disabled?: boolean;                 // Désactiver le composant
}
```

### Utilisation

```tsx
import LogoUpload from '../common/LogoUpload';

const [logoFile, setLogoFile] = useState<File | null>(null);
const [logoPreview, setLogoPreview] = useState<string | null>(null);

const handleLogoChange = (file: File | null, logoUrl?: string) => {
  setLogoFile(file);
  setLogoPreview(logoUrl || null);
};

<LogoUpload
  currentLogo={logoPreview}
  onLogoChange={handleLogoChange}
  size="md"
  className="max-w-xs"
/>
```

### Fonctionnalités

- **Drag & Drop** : Glissez-déposez des images
- **Sélection de fichier** : Clic pour ouvrir le sélecteur
- **Prévisualisation** : Affichage immédiat du logo sélectionné
- **Validation** : Vérification du type (image) et de la taille (max 5MB)
- **Suppression** : Bouton pour retirer le logo
- **Responsive** : Adapté à différentes tailles d'écran

## 🎯 LogoDisplay

Composant pour afficher des logos avec différentes tailles et options de style.

### Props

```typescript
interface LogoDisplayProps {
  logoUrl?: string | null;            // URL du logo à afficher
  alt?: string;                       // Texte alternatif
  size?: 'xs' | 'sm' | 'md' | 'lg' | 'xl';  // Taille d'affichage
  className?: string;                 // Classes CSS additionnelles
  fallbackIcon?: boolean;             // Afficher une icône par défaut si pas de logo
  rounded?: boolean;                  // Coins arrondis (défaut: true)
  bordered?: boolean;                 // Bordure visible (défaut: false)
}
```

### Utilisation

```tsx
import LogoDisplay from '../common/LogoDisplay';

<LogoDisplay
  logoUrl={tenant.logo}
  alt={`Logo de ${tenant.name}`}
  size="md"
  bordered
  rounded
/>
```

### Fonctionnalités

- **Tailles multiples** : xs, sm, md, lg, xl
- **Fallback automatique** : Icône par défaut si le logo ne charge pas
- **Gestion d'erreur** : Remplacement automatique en cas d'échec de chargement
- **Styles configurables** : Bordures, coins arrondis
- **Responsive** : S'adapte à la taille spécifiée

## 🔧 Intégration dans les Formulaires

### Tenant Management

```tsx
// Dans le formulaire de création/modification
<LogoUpload
  currentLogo={logoPreview}
  onLogoChange={handleLogoChange}
  size="md"
  className="max-w-xs"
/>

// Dans l'affichage des cartes
<LogoDisplay
  logoUrl={tenant.logo}
  alt={`Logo de ${tenant.name}`}
  size="md"
  bordered
/>
```

### Site Management

```tsx
// Dans le formulaire de création/modification
<LogoUpload
  currentLogo={logoPreview}
  onLogoChange={handleLogoChange}
  size="md"
  className="max-w-xs"
/>
```

## 📁 Structure des Fichiers

```
frontend/src/components/common/
├── LogoUpload.tsx          # Composant d'upload
├── LogoDisplay.tsx         # Composant d'affichage
└── README_LOGO.md          # Cette documentation

frontend/src/components/demo/
└── LogoDemo.tsx            # Composant de démonstration
```

## 🎨 Personnalisation

### Tailles Disponibles

- **LogoUpload** : sm (20x20), md (32x32), lg (40x40)
- **LogoDisplay** : xs (8x8), sm (12x12), md (16x16), lg (24x24), xl (32x32)

### Styles CSS

Les composants utilisent Tailwind CSS et peuvent être personnalisés via :
- La prop `className` pour des styles additionnels
- Les props `bordered` et `rounded` pour le style de base
- Les variables CSS personnalisées dans `index.css`

## 🚀 Démonstration

Pour tester les composants, utilisez le composant `LogoDemo` :

```tsx
import { LogoDemo } from '../components';

// Dans votre page
<LogoDemo />
```

## 📝 Notes Techniques

- **Format supporté** : JPG, PNG, GIF
- **Taille maximale** : 5MB
- **Stockage** : Les fichiers sont stockés temporairement en base64 pour la prévisualisation
- **Performance** : Utilisation de `URL.createObjectURL()` pour la prévisualisation
- **Accessibilité** : Support des attributs `alt` et gestion des erreurs de chargement
