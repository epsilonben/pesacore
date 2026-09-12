# Modal de Recherche Avancée - Améliorations

## 🎯 Améliorations apportées

### 1. **Réorganisation des champs**
- ✅ **Mots clés en premier** - Le champ de recherche générale est maintenant le premier champ
- ✅ **Interface plus intuitive** - Ordre logique des champs

### 2. **Gestion des dates améliorée**
- ✅ **Dates par défaut** - Affichage des dates de début et fin par défaut (30 derniers jours)
- ✅ **Périodes prédéfinies en option** - Bouton "Périodes prédéfinies" pour accéder aux options rapides
- ✅ **Interface plus claire** - Dates visibles par défaut, périodes en option

### 3. **Intégration SearchableSelect**
- ✅ **Transport** - Véhicules, Remorques, Chauffeurs, Convoyeurs
- ✅ **Acteurs** - Clients, Fournisseurs, Transporteurs, Exportateurs
- ✅ **Chargement dynamique** - Options chargées depuis le backend
- ✅ **Recherche intégrée** - Possibilité de rechercher dans les options

### 4. **Service d'options**
- ✅ **optionsService.ts** - Service centralisé pour charger les options
- ✅ **Chargement parallèle** - Toutes les options chargées en une fois
- ✅ **Gestion d'erreurs** - Gestion robuste des erreurs de chargement

## 🚀 Fonctionnalités

### **Champs de recherche**
1. **Mots clés** (premier champ)
2. **Type de pesée** - Dropdown avec options
3. **Produit** - Dropdown avec options
4. **Statut** - Dropdown avec options
5. **Période de pesée** - Dates par défaut + périodes prédéfinies
6. **Transport** - SearchableSelect pour véhicules, remorques, chauffeurs, convoyeurs
7. **Acteurs** - SearchableSelect pour clients, fournisseurs, transporteurs, exportateurs

### **Périodes prédéfinies**
- Aujourd'hui
- Hier
- Les 7 derniers jours
- Les 15 derniers jours
- Les 30 derniers jours
- Cette année
- L'année dernière
- Période personnalisée

### **SearchableSelect**
- Recherche en temps réel
- Options chargées depuis le backend
- Interface moderne et responsive
- Gestion des états de chargement

## 📁 Fichiers modifiés

### **Nouveaux fichiers**
- `frontend/src/services/optionsService.ts` - Service pour charger les options
- `frontend/src/components/AdvancedSearchModal-README.md` - Documentation

### **Fichiers modifiés**
- `frontend/src/components/AdvancedSearchModal.tsx` - Modal principal
- `frontend/src/components/SearchableSelect.tsx` - Améliorations
- `frontend/src/services/historyService.ts` - Interface et paramètres
- `frontend/src/pages/HistoryPage.tsx` - Intégration du modal

## 🔧 Utilisation

### **Ouvrir le modal**
```tsx
<AdvancedSearchModal
  isOpen={showAdvancedSearch}
  onClose={() => setShowAdvancedSearch(false)}
  onApplyFilters={handleAdvancedSearch}
  currentFilters={filters}
/>
```

### **Charger les options**
```tsx
import optionsService from '@/services/optionsService';

const options = await optionsService.getAllOptions();
```

### **Utiliser SearchableSelect**
```tsx
<SearchableSelect
  value={filters.vehicule || ''}
  onChange={(value) => handleFilterChange('vehicule', value)}
  options={vehiculeOptions}
  placeholder="Sélectionner un véhicule"
  label="Véhicule"
/>
```

## 🎨 Interface utilisateur

### **Design moderne**
- Couleurs cohérentes avec le thème
- Icônes pour chaque section
- Espacement et typographie optimisés
- Responsive design

### **Expérience utilisateur**
- Chargement progressif des options
- Feedback visuel pour les actions
- Gestion des états de chargement
- Messages d'erreur informatifs

## 🔄 Intégration backend

### **Endpoints utilisés**
- `/weighing/api/camions/` - Véhicules
- `/weighing/api/remorques/` - Remorques
- `/weighing/api/chauffeurs/` - Chauffeurs
- `/weighing/api/convoyeurs/` - Convoyeurs
- `/weighing/api/clients/` - Clients
- `/weighing/api/fournisseurs/` - Fournisseurs
- `/weighing/api/transporteurs/` - Transporteurs
- `/weighing/api/exportateurs/` - Exportateurs

### **Paramètres de recherche**
- `search` - Mots clés
- `type_pesee` - Type de pesée
- `produit` - Produit
- `statut` - Statut
- `date_from` / `date_to` - Période
- `camion` - ID du véhicule
- `remorque` - ID de la remorque
- `chauffeur` - ID du chauffeur
- `convoyeur` - ID du convoyeur
- `client` - ID du client
- `fournisseur` - ID du fournisseur
- `transporteur` - ID du transporteur
- `exportateur` - ID de l'exportateur

## 🧪 Test

Utilisez le composant `AdvancedSearchModalDemo` pour tester toutes les fonctionnalités :

```tsx
import AdvancedSearchModalDemo from '@/components/AdvancedSearchModalDemo';

// Dans votre composant
<AdvancedSearchModalDemo />
```

## 📝 Notes

- Les options sont chargées automatiquement à l'ouverture du modal
- Les dates par défaut sont initialisées à 30 derniers jours
- Les périodes prédéfinies sont cachées par défaut
- Tous les champs sont optionnels
- La recherche est case-insensitive
