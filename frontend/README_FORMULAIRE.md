# Formulaire de Pesée - Pesacore

## 🎯 Vue d'ensemble

Le formulaire de pesée a été entièrement refactorisé pour correspondre exactement au design de la maquette fournie. Il comprend maintenant toutes les sections nécessaires pour une gestion complète des pesées.

## 🏗️ Architecture des composants

### Composants principaux

1. **`NouvellePeseePage.tsx`** - Page principale avec gestion des étapes
2. **`HeaderTabs.tsx`** - Onglets du header (Nouvelle pesée / Pesées en attente)
3. **`VehicleInfoSection.tsx`** - Section informations véhicule
4. **`OriginSection.tsx`** - Section origine (provenance, connaissement)
5. **`DestinationSection.tsx`** - Section destination/stockage
6. **`ClientSupplierSection.tsx`** - Section client/fournisseur/exportateur
7. **`QualityAnalysisSection.tsx`** - Section analyse qualité avec onglets
8. **`FormDataDisplay.tsx`** - Composant de débogage (optionnel)

### Composants de sélection

9. **`SearchableSelect.tsx`** - Composant de sélection avec recherche intégrée
10. **`AddButton.tsx`** - Bouton d'ajout avec tooltip
11. **`SearchableSelectDemo.tsx`** - Composant de démonstration

## 📋 Structure du formulaire

### Étape 1 : Informations complètes

#### Type de Pesée et Produit
- **Type** : Réception, Expédition, Transfert
- **PRODUIT** : Sélection du produit (Blé, Maïs, Orge, Soja)

#### Informations Véhicule
- **Véhicule** : Sélection du camion avec bouton d'ajout
- **Remorque** : Sélection de la remorque avec bouton d'ajout
- **Transporteur** : Sélection du transporteur avec bouton d'ajout
- **Chauffeur/Convoyeur** : Sélection du chauffeur avec bouton d'ajout

#### Origine (Section bleue)
- **Provenance** : Lieu de provenance
- **Connaissement** : Numéro de connaissement

#### Destination/Stockage (Section verte)
- **Destination** : Lieu de destination
- **Magasin** : Nom du magasin
- **N° Lot** : Numéro de lot

#### Client/Fournisseur/Exportateur
- **Client** : Sélection du client avec bouton d'ajout
- **Fournisseur** : Sélection du fournisseur avec bouton d'ajout
- **Exportateur** : Sélection de l'exportateur avec bouton d'ajout
- **N° Transfert** : Numéro de transfert avec bouton "Fiche"
- **Sticker** : Numéro de sticker

#### Poids Brut
- Affichage du poids en temps réel
- Boutons "Tarer" et "Enregistrer poids brut"

#### Détails/Analyse Qualité
- **Onglet Détails** :
  - Nombre de sacs déclarés
  - Nombre de sacs sains
  - Nombre de sacs Recond
  - Nombre de sacs humides
  - Nombre de sacs déchirés
  - Observations
- **Onglet Analyse qualité** : En développement

### Étape 2 : Poids Tare
- Récapitulatif de l'étape 1
- Saisie du poids tare
- Calcul automatique du poids net
- Informations complémentaires
- Finalisation de la pesée

## 🎨 Design et UX

### Couleurs et sections
- **Bleu clair** : Section Origine
- **Vert clair** : Section Destination/Stockage
- **Orange** : Boutons d'action et accents
- **Gris** : Champs de saisie et éléments neutres

### Composants de sélection
- **SearchableSelect** : Dropdown avec barre de recherche intégrée
- **AddButton** : Boutons d'ajout avec tooltips informatifs
- **Recherche en temps réel** : Filtrage instantané des options
- **Navigation clavier** : Support complet des raccourcis clavier

### Responsive
- Grille adaptative pour différentes tailles d'écran
- Sidebar qui s'adapte sur mobile
- Formulaire en colonnes sur desktop, empilé sur mobile

## 🔧 Fonctionnalités

### Gestion des étapes
- Navigation entre étape 1 et étape 2
- Validation des données avant passage à l'étape suivante
- Récapitulatif des informations de l'étape 1

### Pesées en attente
- Bouton dédié dans le header
- Modal avec liste des pesées en attente
- Gestion des états de chargement et d'erreur

### Débogage
- Bouton "Afficher données" pour voir le state du formulaire
- Affichage en temps réel des données saisies

## 🚀 Utilisation

### Navigation
1. Cliquer sur "Nouvelle pesée" dans la sidebar
2. Remplir les informations de l'étape 1
3. Cliquer sur "Étape suivante"
4. Saisir le poids tare et finaliser

### Pesées en attente
1. Cliquer sur l'onglet "Pesées en attente" dans le header
2. Consulter la liste des pesées en attente de tare
3. Fermer le modal pour revenir au formulaire

## 📱 Responsive

- **Desktop** : Formulaire en 2 colonnes avec sidebar
- **Tablet** : Formulaire adaptatif avec sidebar réduite
- **Mobile** : Formulaire empilé avec sidebar en overlay

## 🎯 Prochaines étapes

- [ ] Intégration avec l'API backend
- [ ] Validation des champs obligatoires
- [ ] Sauvegarde automatique des brouillons
- [ ] Gestion des erreurs de saisie
- [ ] Export des données en PDF
- [ ] Historique des modifications

## 🐛 Débogage

Pour activer l'affichage des données du formulaire :
1. Cliquer sur le bouton "Afficher données" dans le header
2. Les données s'affichent en temps réel en bas à droite
3. Cliquer à nouveau pour masquer

## 📝 Notes techniques

- Utilisation de React Hooks (useState, useEffect, useRef)
- Composants modulaires et réutilisables
- Gestion d'état centralisée dans le composant parent
- Props typées avec TypeScript
- Classes CSS Tailwind pour le styling
- Icônes FontAwesome pour l'interface
- Composants de sélection avec recherche native (pas de dépendances externes)
- Gestion des clics extérieurs et navigation clavier
