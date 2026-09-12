# Guide de Débogage - Dashboard Multi-Site

## 🚨 Problème Identifié
Les statistiques du dashboard affichent des données fictives au lieu des vraies données du backend.

## 🔍 Étapes de Débogage

### 1. Vérifier la Console du Navigateur
Ouvrir les outils de développement (F12) et vérifier la console pour :
- Erreurs JavaScript
- Logs des appels API
- Messages d'erreur du service dashboard

### 2. Tester les API Individuellement
Utiliser le composant `ApiTest` pour tester chaque endpoint :
- `/sites/tenants/` - Liste des tenants
- `/sites/` - Liste des sites  
- `/auth/users/` - Liste des utilisateurs
- `/weighing/api/pesées/statistiques/` - Statistiques des pesées

### 3. Vérifier l'Authentification
- S'assurer qu'un token d'accès est présent dans `localStorage`
- Vérifier que le token n'est pas expiré
- Confirmer que l'utilisateur a les permissions nécessaires

### 4. Vérifier la Configuration de l'API
- URL de base correcte : `https://api.local.ci/api/v1/`
- Headers d'autorisation corrects
- CORS configuré côté backend

## 🛠️ Outils de Test

### Composant ApiTest
```tsx
import { ApiTest } from './components/administration/ApiTest';

// Utiliser dans une page de test
<ApiTest />
```

### Composant TestPage
```tsx
import { TestPage } from './components/administration/TestPage';

// Page complète de test
<TestPage />
```

## 📊 Logs de Débogage

Le service dashboard affiche maintenant des logs détaillés :
- 🚀 Début de la récupération des statistiques
- 🔍 Récupération de chaque type de données
- 📊 Réponses des API
- ✅ Données extraites et calculées
- ❌ Erreurs rencontrées

## 🔧 Corrections Appliquées

### 1. Gestion Robuste des Réponses API
- Support de différents formats de réponse (`data`, `results`, `data.data`)
- Gestion des erreurs individuelles sans bloquer l'ensemble
- Fallbacks pour les données manquantes

### 2. Logging Détaillé
- Logs pour chaque étape du processus
- Affichage des réponses API complètes
- Traçage des erreurs avec contexte

### 3. Composants de Test
- `ApiTest` : Test direct des endpoints API
- `DashboardTest` : Test avec données simulées
- `TestPage` : Page de test complète

## 🎯 Points de Vérification

### Backend
- [ ] Serveur API accessible
- [ ] Endpoints configurés et fonctionnels
- [ ] Permissions d'accès correctes
- [ ] Données présentes en base

### Frontend
- [ ] Token d'authentification valide
- [ ] Appels API sans erreur CORS
- [ ] Gestion correcte des réponses
- [ ] Calcul des statistiques correct

### Réseau
- [ ] Pas de blocage par le navigateur
- [ ] Headers d'autorisation corrects
- [ ] Réponses HTTP 200/201
- [ ] Format JSON valide

## 🚀 Résolution

1. **Utiliser la page de test** pour identifier le problème
2. **Vérifier les logs** dans la console
3. **Tester les API** individuellement
4. **Corriger la configuration** si nécessaire
5. **Vérifier les permissions** utilisateur

## 📝 Notes de Développement

- Les statistiques se chargent automatiquement au montage du composant
- Rafraîchissement manuel disponible via le bouton de rafraîchissement
- Gestion des erreurs avec messages informatifs
- Support des états de chargement et d'erreur

## 🔗 Liens Utiles

- [Documentation API Backend](../README_DASHBOARD.md)
- [Composant DashboardStats](./DashboardStats.tsx)
- [Service Dashboard](./dashboard.ts)
- [Page de Test](./TestPage.tsx)
