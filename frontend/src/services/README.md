# Services API - Documentation d'utilisation

## Structure des services

### 1. Service API principal (`api.ts`)
Le service principal gère l'authentification et les tickets de pesée existants (compatibilité).

### 2. Service de pesée (`weighing.ts`)
Service dédié au module de pesée avec toutes les nouvelles fonctionnalités.

## Utilisation

### Option 1 : Utilisation directe du service de pesée

```typescript
import weighingService from '../services/weighing';

// Récupérer tous les camions
const camions = await weighingService.getCamions();

// Créer une nouvelle pesée
const nouvellePesee = await weighingService.nouvellePesée({
  camion: 1,
  chauffeur: 1,
  produit: 1,
  fournisseur: 1,
  pont_bascule: 1,
  poids_brut: 25000
});

// Lire le poids depuis un pont bascule
const poids = await weighingService.lirePoids(1);
```

### Option 2 : Utilisation via le service API principal

```typescript
import apiService from '../services/api';

// Accéder au service de pesée
const camions = await apiService.weighing.getCamions();

// Créer une nouvelle pesée
const nouvellePesee = await apiService.weighing.nouvellePesée({
  camion: 1,
  chauffeur: 1,
  produit: 1,
  fournisseur: 1,
  pont_bascule: 1,
  poids_brut: 25000
});

// Utiliser les méthodes existantes
const tickets = await apiService.getWeighingTickets();
```

## Méthodes disponibles

### Camions
- `getCamions(params?)` - Liste paginée des camions
- `getCamion(id)` - Détails d'un camion
- `createCamion(data)` - Créer un camion
- `updateCamion(id, data)` - Mettre à jour un camion
- `deleteCamion(id)` - Supprimer un camion
- `calculerTareMoyenne(id)` - Calculer la tare moyenne
- `getHistoriquePesées(id)` - Historique des pesées

### Chauffeurs
- `getChauffeurs(params?)` - Liste paginée des chauffeurs
- `getChauffeur(id)` - Détails d'un chauffeur
- `createChauffeur(data)` - Créer un chauffeur
- `updateChauffeur(id, data)` - Mettre à jour un chauffeur
- `deleteChauffeur(id)` - Supprimer un chauffeur
- `getHistoriqueLivraisons(id)` - Historique des livraisons

### Produits
- `getProduits(params?)` - Liste paginée des produits
- `getProduit(id)` - Détails d'un produit
- `createProduit(data)` - Créer un produit
- `updateProduit(id, data)` - Mettre à jour un produit
- `deleteProduit(id)` - Supprimer un produit
- `getTypesDisponibles()` - Types de produits disponibles

### Fournisseurs
- `getFournisseurs(params?)` - Liste paginée des fournisseurs
- `getFournisseur(id)` - Détails d'un fournisseur
- `createFournisseur(data)` - Créer un fournisseur
- `updateFournisseur(id, data)` - Mettre à jour un fournisseur
- `deleteFournisseur(id)` - Supprimer un fournisseur

### Ponts Bascules
- `getPontsBascule(params?)` - Liste paginée des ponts bascules
- `getPontBascule(id)` - Détails d'un pont bascule
- `createPontBascule(data)` - Créer un pont bascule
- `updatePontBascule(id, data)` - Mettre à jour un pont bascule
- `deletePontBascule(id)` - Supprimer un pont bascule
- `lirePoids(id)` - Lire le poids actuel
- `effectuerTare(id)` - Effectuer la tare
- `calibrer(id)` - Calibrer le pont
- `obtenirÉtat(id)` - Obtenir l'état du pont

### Pesées
- `getPesées(params?)` - Liste paginée des pesées
- `getPesée(id)` - Détails d'une pesée
- `createPesée(data)` - Créer une pesée
- `updatePesée(id, data)` - Mettre à jour une pesée
- `deletePesée(id)` - Supprimer une pesée
- `nouvellePesée(data)` - Créer une nouvelle pesée (UC01)
- `marquerComplétée(id)` - Marquer comme complétée
- `ajouterObservation(id, data)` - Ajouter une observation
- `refuserPesée(id, data)` - Refuser une pesée
- `getPeséesEnAttenteTare()` - Pesées en attente de tare
- `getStatistiquesPesées()` - Statistiques des pesées

### Tickets
- `getTickets(params?)` - Liste paginée des tickets
- `getTicket(id)` - Détails d'un ticket
- `createTicket(data)` - Créer un ticket
- `updateTicket(id, data)` - Mettre à jour un ticket
- `deleteTicket(id)` - Supprimer un ticket
- `imprimerTicket(id)` - Imprimer un ticket
- `exporterTicketPDF(id)` - Exporter en PDF
- `envoyerTicketEmail(id)` - Envoyer par email

## Avantages de cette approche

1. **Séparation des responsabilités** : Chaque service a un rôle spécifique
2. **Maintenabilité** : Code organisé et facile à maintenir
3. **Réutilisabilité** : Services utilisables indépendamment
4. **Compatibilité** : L'ancien code continue de fonctionner
5. **Évolutivité** : Facile d'ajouter de nouvelles fonctionnalités

## Migration depuis l'ancien code

Si vous aviez du code utilisant directement les méthodes de pesée dans `apiService`, vous pouvez :

1. **Remplacer** : `apiService.getCamions()` → `apiService.weighing.getCamions()`
2. **Ou importer directement** : `import weighingService from './weighing'` puis `weighingService.getCamions()`

Les deux approches sont valides et donnent le même résultat.
