# Guide d'utilisation des Villes de Côte d'Ivoire

## Vue d'ensemble

Ce système permet de gérer et d'utiliser les villes et communes de la Côte d'Ivoire dans vos formulaires React. Il comprend :

- **238 villes et communes** réparties sur **13 régions**
- **API backend** avec endpoints pour récupérer les données
- **Service frontend** avec cache et méthodes utilitaires
- **Composants React** réutilisables pour la sélection
- **Hooks personnalisés** pour faciliter l'intégration

## Structure des données

Chaque ville contient :
```typescript
interface Ville {
  nom: string;           // Nom de la ville/commune
  region: string;        // Région d'appartenance
  type: 'Ville' | 'Commune' | 'Capitale';  // Type de localité
  population: string;    // Population (format string)
}
```

## API Endpoints

### Backend
- `GET /api/v1/villes-ci/` - Récupérer toutes les villes
- `GET /api/v1/villes-ci/regions/` - Récupérer toutes les régions
- `GET /api/v1/villes-ci/stats/` - Récupérer les statistiques

### Paramètres de filtrage
- `?region=NomRegion` - Filtrer par région
- `?type=Ville|Commune|Capitale` - Filtrer par type
- `?search=terme` - Rechercher par nom ou région

## Utilisation des Services

### VillesService (Singleton)

```typescript
import villesService from '@/services/villesService';

// Récupérer toutes les villes
const villes = await villesService.getAllVilles();

// Récupérer les villes par région
const villesLagunes = await villesService.getVillesByRegion('Lagunes');

// Récupérer les villes par type
const villesPrincipales = await villesService.getVillesPrincipales();

// Rechercher des villes
const resultats = await villesService.searchVilles('Abidjan');

// Récupérer les régions
const regions = await villesService.getRegions();

// Récupérer les options pour un select
const options = await villesService.getVillesOptions();
```

### Hook useVilles

```typescript
import { useVilles } from '@/hooks/useVilles';

function MonComposant() {
  const { 
    villes, 
    regions, 
    loading, 
    error, 
    refresh 
  } = useVilles({
    filterByRegion: 'Lagunes',  // Optionnel
    filterByType: 'Ville',      // Optionnel
    autoLoad: true              // Par défaut
  });

  // Utiliser les données...
}
```

## Utilisation des Composants

### VilleSelector

Composant de sélection avec recherche et filtres :

```typescript
import VilleSelector from '@/components/VilleSelector';

function MonFormulaire() {
  const [ville, setVille] = useState('');

  return (
    <VilleSelector
      value={ville}
      onChange={setVille}
      placeholder="Sélectionner une ville..."
      showRegion={true}
      showType={true}
      filterByRegion="Lagunes"  // Optionnel
      filterByType="Ville"      // Optionnel
      required
      label="Ville de destination"
    />
  );
}
```

### Props du VilleSelector

| Prop | Type | Défaut | Description |
|------|------|--------|-------------|
| `value` | `string` | - | Ville sélectionnée |
| `onChange` | `(ville: string) => void` | - | Callback de changement |
| `placeholder` | `string` | "Sélectionner une ville..." | Placeholder |
| `showRegion` | `boolean` | `true` | Afficher la région |
| `showType` | `boolean` | `false` | Afficher le type |
| `filterByRegion` | `string` | - | Filtrer par région |
| `filterByType` | `'Ville' \| 'Commune' \| 'Capitale'` | - | Filtrer par type |
| `disabled` | `boolean` | `false` | Désactiver le composant |
| `required` | `boolean` | `false` | Champ obligatoire |
| `label` | `string` | - | Label du champ |
| `error` | `string` | - | Message d'erreur |

## Exemples d'utilisation

### 1. Formulaire simple

```typescript
function FormulaireSimple() {
  const [villeOrigine, setVilleOrigine] = useState('');
  const [villeDestination, setVilleDestination] = useState('');

  return (
    <form>
      <VilleSelector
        label="Ville d'origine"
        value={villeOrigine}
        onChange={setVilleOrigine}
        required
      />
      
      <VilleSelector
        label="Ville de destination"
        value={villeDestination}
        onChange={setVilleDestination}
        required
      />
    </form>
  );
}
```

### 2. Formulaire avec filtres

```typescript
function FormulaireAvecFiltres() {
  const [region, setRegion] = useState('');
  const [type, setType] = useState('');
  const [ville, setVille] = useState('');

  return (
    <form>
      <select value={region} onChange={(e) => setRegion(e.target.value)}>
        <option value="">Toutes les régions</option>
        {/* Options des régions */}
      </select>
      
      <select value={type} onChange={(e) => setType(e.target.value)}>
        <option value="">Tous les types</option>
        <option value="Ville">Ville</option>
        <option value="Commune">Commune</option>
        <option value="Capitale">Capitale</option>
      </select>
      
      <VilleSelector
        value={ville}
        onChange={setVille}
        filterByRegion={region || undefined}
        filterByType={type as any || undefined}
      />
    </form>
  );
}
```

### 3. Utilisation avec le hook

```typescript
function ComposantAvecHook() {
  const { villes, regions, loading, error } = useVilles();
  
  if (loading) return <div>Chargement...</div>;
  if (error) return <div>Erreur: {error}</div>;
  
  return (
    <div>
      <h2>Villes disponibles: {villes.length}</h2>
      <h3>Régions: {regions.length}</h3>
      
      <VilleSelector
        value=""
        onChange={() => {}}
        placeholder="Choisir une ville..."
      />
    </div>
  );
}
```

## Fonctionnalités avancées

### Cache automatique
Le service utilise un cache de 5 minutes pour éviter les appels API répétés.

### Recherche intelligente
La recherche fonctionne sur le nom de la ville et la région.

### Filtrage en temps réel
Les filtres sont appliqués côté client pour une expérience fluide.

### Gestion d'erreurs
Tous les composants gèrent les erreurs de chargement et d'API.

## Régions disponibles

1. **Lagunes** (46 villes/communes)
2. **Yamoussoukro** (5 villes/communes)
3. **Vallée du Bandama** (15 villes/communes)
4. **Bas-Sassandra** (16 villes/communes)
5. **Haut-Sassandra** (15 villes/communes)
6. **Poro** (22 villes/communes)
7. **Tonkpi** (16 villes/communes)
8. **Gôh** (16 villes/communes)
9. **Gontougo** (16 villes/communes)
10. **Kabadougou** (17 villes/communes)
11. **Lôh-Djiboua** (15 villes/communes)
12. **Hambol** (18 villes/communes)
13. **Tchologo** (21 villes/communes)

## Types de localités

- **Capitale** : Yamoussoukro (1)
- **Ville** : Abidjan, Bouaké, San-Pédro, Daloa, Korhogo, Man, Gagnoa, Bondoukou, Odienné, Divo, Katiola, Ferkessédougou (12)
- **Commune** : Toutes les autres localités (225)

## Performance

- **Cache** : 5 minutes
- **Chargement initial** : ~200ms
- **Recherche** : Instantanée (côté client)
- **Filtrage** : Instantané (côté client)

## Maintenance

Pour ajouter de nouvelles villes, utilisez la commande Django :

```bash
docker exec backend-web-1 python manage.py add_villes_cote_ivoire
```

Cette commande met à jour la base de données avec la liste complète des villes.
