# Composant SiteCountBadge

Composant réutilisable pour afficher le nombre de sites associés à un tenant avec différentes variantes de style et tailles.

## 🎯 Utilisation

```tsx
import SiteCountBadge from '../common/SiteCountBadge';

<SiteCountBadge 
  count={5} 
  size="md" 
  variant="info" 
  showIcon={true}
/>
```

## 📋 Props

```typescript
interface SiteCountBadgeProps {
  count: number;                                    // Nombre de sites
  size?: 'sm' | 'md' | 'lg';                       // Taille du badge (défaut: 'md')
  variant?: 'default' | 'info' | 'warning' | 'success';  // Variante de couleur
  showIcon?: boolean;                               // Afficher l'icône Building2 (défaut: true)
  className?: string;                               // Classes CSS additionnelles
}
```

## 🎨 Variantes

### Variante automatique (default)
- **0 sites** : Couleur grise (neutre)
- **1+ sites** : Couleur bleue (information)

### Variantes manuelles
- **`info`** : Couleur bleue (information)
- **`warning`** : Couleur jaune (avertissement)
- **`success`** : Couleur verte (succès)

## 📏 Tailles

- **`sm`** : Petite taille (text-xs, px-2 py-1)
- **`md`** : Taille moyenne (text-sm, px-3 py-1.5) - **défaut**
- **`lg`** : Grande taille (text-base, px-4 py-2)

## 🔧 Exemples d'utilisation

### Affichage simple
```tsx
<SiteCountBadge count={8} />
```

### Avec variante personnalisée
```tsx
<SiteCountBadge 
  count={0} 
  variant="warning" 
  size="lg"
/>
```

### Sans icône
```tsx
<SiteCountBadge 
  count={12} 
  showIcon={false}
/>
```

### Dans une carte tenant
```tsx
<div className="tenant-card">
  <h3>Nom du Tenant</h3>
  <div className="flex items-center justify-between">
    <span>Code: ABC123</span>
    <SiteCountBadge count={5} size="sm" />
  </div>
</div>
```

### Dans un tableau
```tsx
<table>
  <thead>
    <tr>
      <th>Tenant</th>
      <th>Sites</th>
      <th>Statut</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Tenant Alpha</td>
      <td><SiteCountBadge count={3} size="sm" /></td>
      <td>Actif</td>
    </tr>
  </tbody>
</table>
```

## 🎨 Styles CSS

Le composant utilise Tailwind CSS avec des classes conditionnelles :

- **Couleurs de base** : `bg-{color}-100 text-{color}-700 border-{color}-200`
- **Icônes** : `w-{size} h-{size}` selon la taille du badge
- **Espacement** : `px-{size} py-{size}` selon la taille du badge
- **Typographie** : `text-{size}` selon la taille du badge

## 🔄 Logique automatique

### Variante automatique
```tsx
// Si variant === 'default'
const autoVariant = count > 0 ? 'info' : 'default';
```

### Pluriel automatique
```tsx
{count} site{count !== 1 ? 's' : ''}
// Affiche : "1 site" ou "5 sites"
```

## 📱 Responsive

Le composant s'adapte automatiquement à la taille spécifiée et peut être utilisé dans différents contextes :

- **Cartes** : Taille `sm` ou `md`
- **Tableaux** : Taille `sm`
- **Modals** : Taille `md` ou `lg`
- **En-têtes** : Taille `lg`

## 🚀 Démonstration

Pour tester le composant, utilisez le composant `SiteCountDemo` :

```tsx
import { SiteCountDemo } from '../components';

// Dans votre page
<SiteCountDemo />
```

## 📝 Notes techniques

- **Accessibilité** : Le composant utilise des couleurs sémantiques pour une meilleure lisibilité
- **Performance** : Pas de re-renders inutiles, utilise des props simples
- **Maintenabilité** : Code modulaire et réutilisable
- **Flexibilité** : Supporte toutes les combinaisons de props

## 🔗 Intégration

Le composant est déjà intégré dans :

- **TenantManagement** : Affichage dans les cartes et modals
- **SiteCountDemo** : Composant de démonstration et test
- **Composants futurs** : Peut être utilisé partout où il faut afficher un compte de sites
