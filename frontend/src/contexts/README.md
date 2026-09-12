# Contexte de Pesée

Ce contexte permet de partager les données de pesée entre tous les composants de l'application.

## Utilisation

### 1. Accès aux données de pesée

```tsx
import { useCurrentWeighing, useWeighingLoading, useWeighingError } from '@/contexts/WeighingContext';

function MyComponent() {
  const currentWeighing = useCurrentWeighing();
  const isLoading = useWeighingLoading();
  const error = useWeighingError();

  if (isLoading) return <div>Chargement...</div>;
  if (error) return <div>Erreur: {error}</div>;
  if (!currentWeighing) return <div>Aucune pesée active</div>;

  return <div>Pesée: {currentWeighing.reference}</div>;
}
```

### 2. Mise à jour des données

```tsx
import { useWeighing } from '@/contexts/WeighingContext';

function MyComponent() {
  const { setCurrentWeighing, updateWeighing, refreshWeighing } = useWeighing();

  const handleUpdate = async () => {
    // Mettre à jour partiellement la pesée
    updateWeighing({ statut: 'COMPLETEE' });
    
    // Ou recharger depuis l'API
    await refreshWeighing('123');
  };

  return <button onClick={handleUpdate}>Mettre à jour</button>;
}
```

### 3. Rechargement automatique

```tsx
import { useWeighingRefresh } from '@/hooks/useWeighingRefresh';

function MyComponent() {
  const { manualRefresh, isLoading } = useWeighingRefresh({
    weighingId: '123',
    autoRefresh: true,
    refreshInterval: 30000, // 30 secondes
    onRefresh: (weighing) => console.log('Rechargé:', weighing),
    onError: (error) => console.error('Erreur:', error)
  });

  return <div>Pesée rechargée automatiquement</div>;
}
```

## API

### WeighingContext

- `state`: État actuel du contexte
- `setCurrentWeighing(weighing)`: Définit la pesée actuelle
- `updateWeighing(updates)`: Met à jour partiellement la pesée
- `refreshWeighing(id)`: Recharge la pesée depuis l'API
- `clearWeighing()`: Efface la pesée actuelle
- `setLoading(loading)`: Définit l'état de chargement
- `setError(error)`: Définit l'erreur

### Hooks utilitaires

- `useCurrentWeighing()`: Retourne la pesée actuelle
- `useWeighingLoading()`: Retourne l'état de chargement
- `useWeighingError()`: Retourne l'erreur actuelle

### useWeighingRefresh

- `weighingId`: ID de la pesée à recharger
- `autoRefresh`: Active le rechargement automatique
- `refreshInterval`: Intervalle de rechargement (ms)
- `onRefresh`: Callback appelé après rechargement
- `onError`: Callback appelé en cas d'erreur

## Exemples d'utilisation

### Dans NouvellePeseePage

```tsx
const { setCurrentWeighing, updateWeighing } = useWeighing();
const currentWeighing = useCurrentWeighing();

// Après création d'une pesée
setCurrentWeighing(newWeighing);

// Après mise à jour
updateWeighing({ statut: 'COMPLETEE' });
```

### Dans QualityPage

```tsx
const { updateWeighing } = useWeighing();
const currentWeighing = useCurrentWeighing();

// Après analyse qualité
updateWeighing({ analysisData: analysisResults });
```

### Dans PendingWeighingsList

```tsx
const { setCurrentWeighing } = useWeighing();

const handleSelect = (weighing) => {
  setCurrentWeighing(weighing);
  onWeighingSelect(weighing);
};
```

## Avantages

1. **Synchronisation automatique**: Tous les composants voient les mêmes données
2. **Rechargement centralisé**: Une seule source de vérité pour les données
3. **Performance**: Évite les requêtes API redondantes
4. **Simplicité**: Interface simple et intuitive
5. **Flexibilité**: Support des mises à jour partielles et du rechargement complet
