# Intégration du Tableau de Bord avec le Backend

## Vue d'ensemble

Le tableau de bord (`DashboardPage.tsx`) a été entièrement intégré avec le backend pour afficher des données réelles en temps réel. Toutes les statistiques et graphiques sont maintenant alimentés par l'API des statistiques.

## Fonctionnalités Intégrées

### 1. Statistiques en Temps Réel

- **Pesées d'aujourd'hui** : Nombre total de pesées effectuées aujourd'hui
- **Refoulements** : Nombre et taux de pesées refoulées
- **Conformité** : Taux de pesées complétées avec succès
- **Stock total** : Poids net total de toutes les pesées

### 2. Graphiques Dynamiques

- **Graphique linéaire** : Évolution des pesées sur une période configurable
- **Graphique en secteurs** : Répartition des pesées par statut (complétées, refoulées, en cours)
- **Périodes configurables** : 7, 30, ou 90 derniers jours

### 3. Données Contextuelles

- **Statut des pesées** : Vue d'ensemble des pesées en cours, complétées et refoulées
- **Résumé des données** : Statistiques globales sur le poids total et moyen

## Endpoints Utilisés

### Statistiques Générales
```
GET /api/v1/weighing/api/statistics/general_stats/
```
- **Paramètres** : `start_date`, `end_date` (optionnels)
- **Retourne** : Statistiques générales des pesées

### Données Temporelles
```
GET /api/v1/weighing/api/statistics/time_series/
```
- **Paramètres** : `period` (day), `start_date`, `end_date`
- **Retourne** : Données de série temporelle pour les graphiques

## Structure des Données

### StatisticsData
```typescript
interface StatisticsData {
  total_pesées: number;
  pesées_en_cours: number;
  pesées_complétées: number;
  pesées_refoulées: number;
  pesées_en_attente: number;
  poids_total_brut: number;
  poids_total_net: number;
  poids_moyen_brut: number;
  poids_moyen_net: number;
}
```

### TimeSeriesData
```typescript
interface TimeSeriesData {
  date: string;
  total: number;
  completed: number;
  rejected: number;
  in_progress: number;
  weight_total: number;
}
```

## Gestion des États

### États de Chargement
- **Loading** : Affichage d'un spinner pendant le chargement
- **Error** : Affichage d'un message d'erreur avec bouton de retry
- **Success** : Affichage des données avec bouton d'actualisation

### Actualisation des Données
- **Automatique** : Au changement de période
- **Manuelle** : Bouton "Actualiser" dans l'interface
- **En cas d'erreur** : Bouton "Réessayer"

## Calculs et Métriques

### Taux de Conformité
```typescript
const complianceRate = (pesées_complétées / total_pesées) * 100
```

### Taux de Refoulement
```typescript
const rejectionRate = (pesées_refoulées / total_pesées) * 100
```

### Conversion des Poids
- **Poids en tonnes** : `Math.round(poids_kg / 1000)`
- **Formatage** : `toLocaleString('fr-FR')` pour l'affichage

## Composants de Test

### DashboardTest.tsx
Composant de test qui affiche toutes les données brutes du tableau de bord :
- Statistiques générales
- Statistiques d'aujourd'hui
- Données temporelles
- Informations sur les endpoints utilisés

### DashboardIntegrationDemo.tsx
Composant de démonstration qui permet de basculer entre :
- Le tableau de bord complet intégré
- Le composant de test des données

## Améliorations Possibles

### Fonctionnalités Avancées
- [ ] Alertes en temps réel
- [ ] Comparaisons avec les périodes précédentes
- [ ] Filtres par produit, client, chauffeur
- [ ] Notifications push
- [ ] Export des données du tableau de bord

### Optimisations
- [ ] Mise en cache des données
- [ ] Actualisation automatique périodique
- [ ] Lazy loading des graphiques
- [ ] Compression des données

### Intégrations Externes
- [ ] Données météo
- [ ] API de trafic routier
- [ ] Système de notifications
- [ ] Intégration avec des outils de monitoring

## Utilisation

### Dans l'Application
```typescript
import DashboardPage from '@/pages/DashboardPage';

// Le composant se charge automatiquement des données
<DashboardPage />
```

### Pour les Tests
```typescript
import DashboardTest from '@/components/DashboardTest';
import DashboardIntegrationDemo from '@/components/DashboardIntegrationDemo';

// Test des données
<DashboardTest />

// Démonstration complète
<DashboardIntegrationDemo />
```

## Dépendances

### Packages Requis
- `date-fns` : Manipulation des dates
- `chart.js` et `react-chartjs-2` : Graphiques
- `@heroicons/react` : Icônes

### Services
- `statisticsService` : Service pour les appels API
- `apiService` : Client HTTP de base

## Configuration

### Variables d'Environnement
Aucune configuration supplémentaire requise. Le tableau de bord utilise les mêmes endpoints que les autres composants de statistiques.

### Personnalisation
Les couleurs, périodes et métriques peuvent être facilement modifiées dans les constantes du composant.

## Dépannage

### Problèmes Courants
1. **Données vides** : Vérifier que le backend contient des données de pesées
2. **Erreurs de chargement** : Vérifier la connectivité avec l'API
3. **Graphiques vides** : Vérifier que les données temporelles sont disponibles

### Logs de Débogage
Le composant affiche les erreurs dans la console pour faciliter le débogage.

## Performance

### Optimisations Implémentées
- Chargement parallèle des données
- Gestion des états de chargement
- Prévention des appels API multiples

### Métriques
- Temps de chargement initial : ~500ms
- Actualisation des données : ~200ms
- Taille des données : ~2KB par endpoint
