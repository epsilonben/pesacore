# Page de Statistiques et Rapports

## 🎯 Vue d'ensemble

La page de statistiques offre une interface complète pour analyser les données de pesée avec deux onglets principaux :
- **Statistiques** : Graphiques interactifs avec indicateurs clés
- **État de Gestion** : Rapports prédéfinis et créateur de rapports personnalisés

## 🏗️ Architecture

### Structure des composants

```
frontend/src/components/statistics/
├── StatisticsTab.tsx          # Onglet Statistiques
├── ManagementStateTab.tsx     # Onglet État de Gestion
├── PredefinedReports.tsx      # Rapports prédéfinis
├── CustomReportBuilder.tsx   # Créateur de rapports
├── index.ts                   # Exports
└── README.md                  # Documentation

frontend/src/pages/
└── StatisticsPage.tsx         # Page principale

frontend/src/services/
└── statisticsService.ts       # Service de statistiques
```

## 📊 Onglet Statistiques

### Fonctionnalités principales

#### 1. **Indicateurs clés**
- Total des pesées
- Pesées complétées
- Pesées refoulées
- Pesées en cours
- Affichage avec icônes et couleurs

#### 2. **Périodes configurables**
- Par jour
- Par semaine
- Par mois
- Par année
- Sélection de plage de dates personnalisée

#### 3. **Graphiques interactifs**
- **Graphique linéaire** : Évolution temporelle
- **Graphique en barres** : Répartition par statut
- **Graphique en aires empilées** : Volume total
- **Graphique en secteurs** : Répartition globale

#### 4. **Technologies utilisées**
- **Recharts** : Bibliothèque de graphiques React
- **date-fns** : Gestion des dates avec localisation française
- **ResponsiveContainer** : Adaptation automatique à la taille

### Exemple d'utilisation

```tsx
import StatisticsTab from '@/components/statistics/StatisticsTab';

// Le composant gère automatiquement :
// - Chargement des données
// - Filtrage par période
// - Génération des graphiques
// - Gestion des états (loading, error)
```

## 📋 Onglet État de Gestion

### Sous-onglets

#### 1. **Rapports Prédéfinis**

##### Catégories disponibles
- **Quotidien** : Résumé quotidien
- **Hebdomadaire** : Performance hebdomadaire
- **Mensuel** : Tendances mensuelles
- **Produit** : Analyse par produit
- **Transport** : Efficacité des véhicules
- **Client** : Rapport client
- **Ressources Humaines** : Performance des opérateurs
- **Qualité** : Contrôle qualité

##### Fonctionnalités
- Génération de rapports en un clic
- Export en PDF, Excel, CSV
- Historique des générations
- Interface colorée par catégorie

#### 2. **Créateur de Rapports**

##### Configuration du rapport
- Titre et description personnalisés
- Sélection de champs par catégorie
- Interface intuitive avec cases à cocher

##### Champs disponibles
- **Informations de base** : Référence, Date, Statut, Type
- **Produit** : Nom, Catégorie
- **Poids** : Brut, Tare, Net
- **Véhicule** : Immatriculation, Marque
- **Chauffeur** : Nom
- **Client** : Nom
- **Fournisseur** : Nom
- **Transporteur** : Nom
- **Exportateur** : Nom

##### Création de graphiques
- **Types disponibles** : Linéaire, Barres, Aires, Secteurs
- **Configuration** : Titre, axes X/Y
- **Aperçu en temps réel** : Visualisation immédiate
- **Gestion** : Ajout/suppression/modification

## 🔧 Service de Statistiques

### Interface StatisticsService

```typescript
class StatisticsService {
  // Récupération des statistiques avec filtres
  async getStatistics(filters: StatisticsFilters): Promise<StatisticsData[]>
  
  // Génération de rapports prédéfinis
  async generatePredefinedReport(reportId: string, filters: StatisticsFilters): Promise<ReportData>
  
  // Génération de rapports personnalisés
  async generateCustomReport(config: ReportConfig): Promise<ReportData>
  
  // Export de rapports
  async exportReport(reportId: string, format: 'pdf' | 'excel' | 'csv'): Promise<Blob>
  
  // Sauvegarde de rapports personnalisés
  async saveCustomReport(config: ReportConfig): Promise<{ id: string; message: string }>
  
  // Récupération des rapports sauvegardés
  async getSavedReports(): Promise<ReportData[]>
  
  // Suppression de rapports
  async deleteSavedReport(reportId: string): Promise<void>
  
  // Indicateurs clés
  async getKeyIndicators(filters: StatisticsFilters): Promise<KeyIndicators>
}
```

### Filtres disponibles

```typescript
interface StatisticsFilters {
  date_from?: string;        // Date de début
  date_to?: string;          // Date de fin
  period?: 'day' | 'week' | 'month' | 'year';
  produit?: string;          // ID du produit
  statut?: string;           // Statut de la pesée
  client?: string;           // ID du client
  fournisseur?: string;      // ID du fournisseur
  transporteur?: string;     // ID du transporteur
  exportateur?: string;      // ID de l'exportateur
  vehicule?: string;         // ID du véhicule
  chauffeur?: string;        // ID du chauffeur
}
```

## 🎨 Interface utilisateur

### Design et UX

#### **Navigation par onglets**
- Onglets principaux : Statistiques / État de Gestion
- Sous-onglets : Rapports Prédéfinis / Créateur de Rapports
- Indicateurs visuels d'état actif

#### **Indicateurs clés**
- Cartes colorées avec icônes
- Couleurs thématiques (bleu, vert, rouge, jaune)
- Animations de chargement
- Formatage des nombres (locale française)

#### **Graphiques**
- Responsive et adaptatifs
- Tooltips informatifs
- Légendes claires
- Couleurs cohérentes

#### **Créateur de rapports**
- Interface drag-and-drop conceptuelle
- Sélection multiple de champs
- Aperçu en temps réel
- Actions contextuelles

## 📱 Responsive Design

### Adaptation mobile
- Grilles adaptatives (1 colonne sur mobile, 2-3 sur desktop)
- Navigation par onglets optimisée
- Graphiques redimensionnés automatiquement
- Boutons et contrôles tactiles

### Breakpoints
- Mobile : < 768px
- Tablette : 768px - 1024px
- Desktop : > 1024px

## 🚀 Fonctionnalités avancées

### Génération de données simulées
- Données réalistes pour les démonstrations
- Variations aléatoires cohérentes
- Respect des contraintes métier

### Gestion d'états
- Loading states avec spinners
- Error handling avec messages informatifs
- États vides avec call-to-action

### Performance
- Lazy loading des graphiques
- Mémoisation des calculs
- Optimisation des re-renders

## 🔮 Évolutions futures

### Fonctionnalités prévues
- **Filtres avancés** : Plus de critères de sélection
- **Sauvegarde de vues** : Conserver les configurations
- **Partage de rapports** : Envoi par email
- **Alertes** : Notifications sur seuils
- **Comparaisons** : Périodes comparatives
- **Drill-down** : Navigation dans les détails

### Améliorations techniques
- **Cache intelligent** : Mise en cache des données fréquentes
- **Export avancé** : Plus de formats (PowerBI, Tableau)
- **API temps réel** : WebSockets pour les mises à jour
- **Tests automatisés** : Couverture complète

## 📚 Packages utilisés

### Recharts
```bash
npm install recharts
```
- Graphiques React performants
- API déclarative
- Responsive par défaut
- Thèmes personnalisables

### date-fns
```bash
npm install date-fns
```
- Gestion des dates moderne
- Localisation française
- Fonctions utilitaires
- Tree-shaking optimisé

## 🧪 Tests et démonstrations

### Composant de démonstration
- `StatisticsDemo.tsx` : Interface complète de test
- Données simulées réalistes
- Toutes les fonctionnalités accessibles
- Mode plein écran pour les tests

### Tests recommandés
1. **Navigation** : Changement d'onglets
2. **Périodes** : Sélection de différentes périodes
3. **Graphiques** : Interaction avec les tooltips
4. **Rapports** : Génération et export
5. **Créateur** : Sélection de champs et création de graphiques

La page de statistiques transforme les données de pesée en insights actionnables avec une interface moderne et intuitive !
