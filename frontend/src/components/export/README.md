# Système d'Export avec Sélection de Champs

## 🎯 Vue d'ensemble

Le système d'export avec sélection de champs permet aux utilisateurs de choisir précisément quels champs inclure dans leurs exports PDF, Excel et CSV. Cette fonctionnalité offre une flexibilité maximale pour adapter les exports aux besoins spécifiques de chaque utilisateur.

## 🏗️ Architecture

### Composants principaux

#### 1. **FieldSelector**
- **Fichier**: `FieldSelector.tsx`
- **Rôle**: Interface de sélection des champs avec organisation par catégories
- **Fonctionnalités**:
  - Sélection/désélection individuelle ou par catégorie
  - Champs requis (non désélectionnables)
  - Aperçu des valeurs pour le premier élément
  - Compteurs de sélection par catégorie

#### 2. **ExportModal**
- **Fichier**: `ExportModal.tsx`
- **Rôle**: Modal complet pour la configuration et l'exécution des exports
- **Fonctionnalités**:
  - Sélection du titre et nom de fichier
  - Intégration du FieldSelector
  - Gestion des erreurs d'export
  - Interface adaptée au type d'export (PDF/Excel/CSV)

#### 3. **ExportService** (modifié)
- **Fichier**: `exportService.ts`
- **Rôle**: Service d'export avec support des champs personnalisés
- **Nouvelles fonctionnalités**:
  - Interface `ExportOptions` pour la configuration
  - Imports dynamiques pour une meilleure performance
  - Génération dynamique des en-têtes et données
  - Gestion d'erreurs améliorée

### Configuration des champs

#### 1. **exportFieldsConfig.ts**
- **Rôle**: Configuration centralisée des champs disponibles
- **Fonctionnalités**:
  - Définition de tous les champs avec leurs propriétés
  - Groupement par catégories logiques
  - Configuration des champs requis et par défaut
  - Fonctions de récupération des valeurs depuis les données

#### 2. **Catégories de champs**
- **Informations de base**: Référence, Date, Statut, Type
- **Produit**: Nom, Code, Catégorie
- **Poids**: Brut, Tare, Net, Théorique
- **Véhicule**: Immatriculation, Marque, Modèle, Propriétaire
- **Remorque**: Immatriculation, Marque, Modèle
- **Chauffeur**: Nom, Prénom, Téléphone, Email
- **Convoyeur**: Nom, Téléphone
- **Client**: Nom, Code, Adresse, Téléphone
- **Fournisseur**: Nom, Code, Adresse
- **Transporteur**: Nom, Code
- **Exportateur**: Nom, Code
- **Informations supplémentaires**: Observations, En Stock, Dates, Utilisateurs

## 🚀 Utilisation

### Intégration dans HistoryPage

```tsx
import ExportModal from '@/components/export/ExportModal';

// États
const [showExportModal, setShowExportModal] = useState(false);
const [exportType, setExportType] = useState<'pdf' | 'excel' | 'csv'>('pdf');

// Fonction de gestion
const handleExportClick = (type: 'pdf' | 'excel' | 'csv') => {
  setExportType(type);
  setShowExportModal(true);
};

// Boutons d'export
<button onClick={() => handleExportClick('pdf')}>
  <i className="fas fa-file-pdf mr-1"></i>
  PDF
</button>

// Modal d'export
<ExportModal
  isOpen={showExportModal}
  onClose={() => setShowExportModal(false)}
  weighings={weighings}
  exportType={exportType}
/>
```

### Configuration personnalisée

```typescript
import { getAvailableExportFields, getDefaultFieldsForExport } from '@/services/exportFieldsConfig';

// Obtenir tous les champs disponibles
const availableFields = getAvailableExportFields();

// Obtenir les champs par défaut pour un type d'export
const defaultFields = getDefaultFieldsForExport('pdf');

// Configuration d'export personnalisée
const exportOptions: ExportOptions = {
  fields: availableFields,
  selectedFieldKeys: ['reference', 'date_heure', 'statut', 'produit_nom'],
  filename: 'mon_export_personnalise.pdf',
  title: 'Mon Rapport Personnalisé'
};
```

## 📊 Types d'export et configurations par défaut

### PDF
- **Champs par défaut**: Informations de base + Produit + Poids + Véhicule + Chauffeur
- **Optimisé pour**: Rapports concis et professionnels
- **Formatage**: En-têtes colorés, lignes alternées, colonnes ajustées

### Excel
- **Champs par défaut**: Plus de détails incluant tous les acteurs
- **Optimisé pour**: Analyse de données et traitement
- **Formatage**: Colonnes ajustées automatiquement, format Excel natif

### CSV
- **Champs par défaut**: Champs essentiels uniquement
- **Optimisé pour**: Import dans d'autres systèmes
- **Formatage**: Format CSV standard avec guillemets

## 🎨 Interface utilisateur

### FieldSelector
- **Organisation**: Catégories pliables/dépliables
- **Sélection**: Cases à cocher avec états visuels
- **Actions**: Sélection/désélection par catégorie ou globale
- **Aperçu**: Valeurs d'exemple pour le premier élément
- **Compteurs**: Nombre de champs sélectionnés par catégorie

### ExportModal
- **Header**: Icône du type d'export, titre, nombre d'éléments
- **Configuration**: Titre et nom de fichier personnalisables
- **Sélection**: Intégration complète du FieldSelector
- **Actions**: Boutons Annuler/Exporter avec états de chargement
- **Erreurs**: Affichage des erreurs avec icônes

## 🔧 Fonctionnalités avancées

### Gestion des champs requis
- Les champs marqués comme `required: true` ne peuvent pas être désélectionnés
- Affichage visuel distinct (fond bleu, texte gras)
- Indication "(Requis)" dans l'interface

### Aperçu des données
- Affichage d'un aperçu de la valeur pour chaque champ
- Troncature automatique des valeurs longues
- Basé sur le premier élément de la liste

### Configuration dynamique
- Largeur des colonnes ajustée automatiquement selon le type de champ
- Formatage des valeurs selon le contexte (poids avec "kg", dates formatées)
- Gestion des valeurs nulles avec "N/A"

### Performance optimisée
- Imports dynamiques des bibliothèques d'export
- Chargement à la demande des packages lourds
- Gestion d'erreurs robuste avec messages détaillés

## 📁 Structure des fichiers

```
frontend/src/components/export/
├── FieldSelector.tsx          # Sélecteur de champs
├── ExportModal.tsx           # Modal d'export complet
├── ExportFieldsDemo.tsx      # Démonstration du système
├── index.ts                  # Exports du module
└── README.md                 # Cette documentation

frontend/src/services/
├── exportService.ts          # Service d'export modifié
└── exportFieldsConfig.ts     # Configuration des champs
```

## 🧪 Tests et démonstrations

### ExportFieldsDemo
- Composant de démonstration complet
- Données de test avec tous les champs remplis
- Interface interactive pour tester toutes les fonctionnalités
- Statistiques en temps réel

### Intégration dans AdvancedSearchModalDemo
- Démonstration dans le contexte de l'application
- Tests avec des données réelles
- Validation de l'intégration complète

## 🎯 Avantages

### Pour les utilisateurs
- **Flexibilité**: Choix précis des champs à exporter
- **Efficacité**: Exports adaptés aux besoins spécifiques
- **Simplicité**: Interface intuitive avec aperçus
- **Rapidité**: Configuration rapide avec sélections par défaut

### Pour les développeurs
- **Maintenabilité**: Configuration centralisée des champs
- **Extensibilité**: Ajout facile de nouveaux champs
- **Réutilisabilité**: Composants modulaires
- **Performance**: Imports dynamiques et optimisations

### Pour l'organisation
- **Standardisation**: Formats d'export cohérents
- **Traçabilité**: Historique des exports avec métadonnées
- **Intégration**: Compatibilité avec les systèmes externes
- **Évolutivité**: Adaptation aux besoins changeants

## 🔮 Évolutions futures

### Fonctionnalités possibles
- **Templates d'export**: Sauvegarde de configurations récurrentes
- **Exports programmés**: Planification automatique d'exports
- **Filtres avancés**: Sélection de champs basée sur des critères
- **Formats supplémentaires**: Support d'autres formats (JSON, XML)
- **Personnalisation**: Interface utilisateur personnalisable
- **Partage**: Partage de configurations entre utilisateurs

### Améliorations techniques
- **Cache**: Mise en cache des configurations fréquentes
- **Compression**: Compression automatique des gros exports
- **Streaming**: Export en streaming pour de très gros volumes
- **Validation**: Validation des données avant export
- **Notifications**: Notifications de fin d'export

Le système d'export avec sélection de champs transforme l'expérience d'export en offrant une flexibilité maximale tout en maintenant la simplicité d'utilisation. Il s'adapte parfaitement aux besoins variés des utilisateurs de la plateforme Pesacore.
