# Système de Gestion des Remorques

Ce module permet de gérer la flotte de remorques de l'entreprise, incluant leurs caractéristiques techniques, leur statut et leur suivi.

## Fonctionnalités

### 🚛 Gestion des Remorques
- **Ajout** de nouvelles remorques avec validation des données
- **Modification** des informations existantes
- **Suppression** avec confirmation
- **Consultation** des détails complets

### 📊 Tableau de Bord
- Statistiques en temps réel (total, actives, en maintenance, hors service)
- Vue d'ensemble de la flotte
- Filtrage et recherche avancés

### 🔍 Recherche et Filtrage
- Recherche par numéro, type, propriétaire
- Tri par colonnes (numéro, type, capacité, propriétaire, statut, date)
- Pagination des résultats

## Structure des Composants

### Modals
- `AddTrailerModal` - Formulaire d'ajout de remorque
- `EditTrailerModal` - Formulaire de modification
- `DeleteTrailerModal` - Confirmation de suppression
- `TrailerDetailsModal` - Affichage des détails complets

### Tableaux
- `TrailersTable` - Tableau principal avec toutes les fonctionnalités

### Pages
- `TrailersPage` - Page principale de gestion

## Modèle de Données

### Interface Trailer
```typescript
interface Trailer {
  id: string;
  numero: string;                    // Numéro unique de la remorque
  type: 'plateau' | 'benne' | 'citerne' | 'frigorifique' | 'couvert' | 'autre';
  capacite: number;                  // Capacité en kg
  longueur: number;                  // Longueur en mètres
  largeur: number;                   // Largeur en mètres
  hauteur: number;                   // Hauteur en mètres
  proprietaire: string;              // Nom du propriétaire
  statut: 'actif' | 'maintenance' | 'hors-service';
  dateCreation?: string;             // Date de création
  dateModification?: string;         // Dernière modification
  notes?: string;                    // Notes additionnelles
}
```

### Types de Remorques
- **Plateau** - Remorque à plateau ouvert
- **Benne** - Remorque benne basculante
- **Citerne** - Remorque citerne pour liquides
- **Frigorifique** - Remorque frigorifique
- **Couvert** - Remorque couverte
- **Autre** - Autres types

### Statuts
- **Actif** - Remorque en service
- **Maintenance** - En cours de maintenance
- **Hors service** - Temporairement indisponible

## Utilisation

### Navigation
La page est accessible via :
- Menu latéral : "Remorques"
- Navigation supérieure : "Remorques"

### Ajout d'une Remorque
1. Cliquer sur "Ajouter une remorque"
2. Remplir le formulaire avec les informations requises
3. Valider la création

### Modification
1. Cliquer sur l'icône de modification dans le tableau
2. Modifier les champs souhaités
3. Enregistrer les modifications

### Suppression
1. Cliquer sur l'icône de suppression
2. Confirmer l'action dans le modal
3. La remorque est supprimée définitivement

### Consultation des Détails
1. Cliquer sur l'icône de visualisation
2. Consulter toutes les informations
3. Option de modification directe

## Validation des Données

### Champs Obligatoires
- Numéro de la remorque
- Type
- Capacité (doit être > 0)
- Dimensions (doivent être > 0)
- Propriétaire

### Règles de Validation
- Capacité : nombre entier positif
- Dimensions : nombres décimaux positifs
- Numéro : chaîne non vide
- Type : sélection dans la liste prédéfinie

## Interface Utilisateur

### Design
- Interface moderne et responsive
- Couleurs cohérentes avec le thème de l'application
- Icônes intuitives pour les actions
- Formulaires clairs et bien structurés

### Responsive
- Adaptation automatique aux différentes tailles d'écran
- Navigation mobile optimisée
- Tableau avec défilement horizontal sur petits écrans

## Intégration

### Routage
- Route : `/trailers`
- Protection par authentification
- Intégration dans le layout principal

### Navigation
- Ajout dans le menu latéral
- Ajout dans la navigation supérieure
- Icône TruckIcon pour l'identification

## Développement

### Dépendances
- React 18+
- TypeScript
- Tailwind CSS
- Heroicons
- React Router

### Structure des Fichiers
```
src/
├── components/
│   ├── modals/
│   │   ├── AddTrailerModal.tsx
│   │   ├── EditTrailerModal.tsx
│   │   ├── DeleteTrailerModal.tsx
│   │   └── TrailerDetailsModal.tsx
│   └── tables/
│       └── TrailersTable.tsx
├── pages/
│   └── TrailersPage.tsx
├── types/
│   └── trailer.ts
└── App.tsx (routage)
```

### Extensibilité
Le système est conçu pour être facilement extensible :
- Ajout de nouveaux types de remorques
- Intégration avec d'autres modules (maintenance, planning)
- API backend pour persistance des données
- Notifications et alertes

## Maintenance

### Bonnes Pratiques
- Validation stricte des données
- Gestion des erreurs utilisateur
- Interface intuitive et accessible
- Code TypeScript typé
- Composants réutilisables

### Tests
- Validation des formulaires
- Gestion des états
- Responsive design
- Accessibilité

## Support

Pour toute question ou problème :
- Vérifier la console pour les erreurs
- Contrôler la validation des formulaires
- Vérifier la cohérence des données
- Consulter la documentation TypeScript
