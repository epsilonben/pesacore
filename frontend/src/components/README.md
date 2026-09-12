# Composants Transporteur

Ce dossier contient tous les composants liés à la gestion des transporteurs dans l'application.

## 🚚 Composants Disponibles

### 1. TransporteurManagement
**Fichier:** `administration/TransporteurManagement.tsx`

Composant principal pour la gestion des transporteurs avec :
- Tableau des transporteurs existants
- Bouton d'ajout de nouveau transporteur
- Actions d'édition et suppression
- Gestion des états de chargement

**Utilisation:**
```tsx
import { TransporteurManagement } from '../components/administration';

<TransporteurManagement />
```

### 2. TransporteurSelect
**Fichier:** `TransporteurSelect.tsx`

Composant de sélection simple avec :
- Recherche par nom ou zone
- Validation des champs requis
- Gestion des états de chargement
- Interface accessible

**Utilisation:**
```tsx
import TransporteurSelect from '../components/TransporteurSelect';

<TransporteurSelect
  value={selectedTransporteurId}
  onChange={setSelectedTransporteurId}
  placeholder="Choisir un transporteur"
  required
/>
```

### 3. TransporteurSelectWithAdd
**Fichier:** `TransporteurSelectWithAdd.tsx`

Composant de sélection avancé avec :
- Toutes les fonctionnalités de TransporteurSelect
- Bouton d'ajout de nouveau transporteur intégré
- Création automatique et sélection
- Modale d'ajout intégrée

**Utilisation:**
```tsx
import TransporteurSelectWithAdd from '../components/TransporteurSelectWithAdd';

<TransporteurSelectWithAdd
  value={selectedTransporteurId}
  onChange={setSelectedTransporteurId}
  placeholder="Choisir ou ajouter un transporteur"
  required
/>
```

### 4. Modales

#### AddTransporteurModal
**Fichier:** `modals/AddTransporteurModal.tsx`

Modale pour ajouter un nouveau transporteur avec validation des champs.

#### EditTransporteurModal
**Fichier:** `modals/EditTransporteurModal.tsx`

Modale pour éditer un transporteur existant avec formulaire pré-rempli.

## 🔧 Types TypeScript

### Transporteur
```typescript
interface Transporteur {
  id: number;
  nom: string;
  adresse: string;
  telephone: string;
  email: string;
  zone: string;
  statut: string;
  statut_display: string;
  created_at: string;
  updated_at: string;
}
```

### TransporteurCreate
```typescript
interface TransporteurCreate {
  nom: string;
  adresse: string;
  telephone: string;
  email?: string;
  zone: string;
  statut?: string;
}
```

## 📡 API Backend

### Endpoints
- `GET /api/v1/weighing/api/transporteurs/` - Liste des transporteurs
- `POST /api/v1/weighing/api/transporteurs/` - Créer un transporteur
- `GET /api/v1/weighing/api/transporteurs/{id}/` - Détails d'un transporteur
- `PATCH /api/v1/weighing/api/transporteurs/{id}/` - Modifier un transporteur
- `DELETE /api/v1/weighing/api/transporteurs/{id}/` - Supprimer un transporteur

### Service Frontend
```typescript
import weighingService from '../services/weighing';

// Récupérer la liste
const response = await weighingService.getTransporteurs();

// Créer un transporteur
const response = await weighingService.createTransporteur(transporteurData);

// Modifier un transporteur
const response = await weighingService.updateTransporteur(id, transporteurData);

// Supprimer un transporteur
await weighingService.deleteTransporteur(id);
```

## 🎨 Styles et Classes CSS

Les composants utilisent Tailwind CSS avec :
- **Couleurs:** Bleu pour les actions principales, rouge pour les suppressions
- **Espacement:** Système de spacing cohérent (p-6, space-y-6, etc.)
- **Responsive:** Design adaptatif pour mobile et desktop
- **Accessibilité:** Focus states, contrastes appropriés

## 🧪 Tests et Démonstration

### Composant de Démonstration
**Fichier:** `demo/TransporteurDemo.tsx`

Composant de test qui montre l'utilisation de tous les composants de transporteur.

### Données de Test
Le backend contient 4 transporteurs de test :
1. Transport Express CI (Abidjan)
2. Logistique Plus (Yamoussoukro)
3. Transport Maritime SA (San Pedro)
4. Express Nord (Korhogo)

## 🔄 État et Gestion des Données

### États Locaux
- `transporteurs`: Liste des transporteurs chargés
- `loading`: État de chargement
- `selectedTransporteur`: Transporteur sélectionné
- `errors`: Erreurs de validation

### Mise à Jour
- Rechargement automatique après création/modification
- Gestion optimiste des mises à jour
- Gestion des erreurs avec retry

## 🚀 Utilisation Avancée

### Intégration dans les Formulaires
```tsx
import TransporteurSelectWithAdd from '../components/TransporteurSelectWithAdd';

const [formData, setFormData] = useState({
  transporteur: null,
  // ... autres champs
});

<TransporteurSelectWithAdd
  value={formData.transporteur}
  onChange={(value) => setFormData(prev => ({ ...prev, transporteur: value }))}
  required
/>
```

### Personnalisation des Styles
```tsx
<TransporteurSelect
  className="custom-transporteur-select"
  // ... autres props
/>
```

## 📝 Notes de Développement

- Tous les composants sont écrits en TypeScript
- Utilisation des hooks React modernes (useState, useEffect)
- Gestion d'erreur robuste avec try/catch
- Validation des formulaires côté client
- Support complet de l'accessibilité
- Tests automatisés recommandés pour les composants critiques

## 🔗 Dépendances

- React 18+
- TypeScript 4.5+
- Tailwind CSS 3.0+
- Heroicons (pour les icônes)
- Services d'API personnalisés
