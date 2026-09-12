# 🔧 Guide Utilisateur

## Vue d'ensemble

Ce guide vous accompagne dans l'utilisation de l'application Pont Bascule CCA, de l'installation à l'utilisation avancée du mode offline.

## 📱 Installation de l'Application

### Installation PWA (Recommandée)

1. **Ouvrir l'application** dans votre navigateur
2. **Chercher l'icône d'installation** dans la barre d'adresse ou le menu
3. **Cliquer sur "Installer"** ou "Ajouter à l'écran d'accueil"
4. **Confirmer l'installation** dans la boîte de dialogue

### Avantages de l'installation PWA
- ✅ **Accès rapide** depuis l'écran d'accueil
- ✅ **Fonctionnement offline** complet
- ✅ **Notifications push** pour les alertes
- ✅ **Interface native** sans barre d'adresse
- ✅ **Synchronisation automatique** des données

## 🔐 Connexion et Authentification

### Première Connexion

1. **Saisir vos identifiants** :
   - Nom d'utilisateur
   - Mot de passe
2. **Cliquer sur "Se connecter"**
3. **Compléter l'authentification 2FA** si activée
4. **Sélectionner votre site** si multi-site

### Authentification à Deux Facteurs (2FA)

Si votre compte a l'2FA activé :

1. **Scanner le QR code** avec votre application d'authentification
2. **Saisir le code** généré par l'application
3. **Confirmer la connexion**

### Gestion des Sessions

- **Sessions multiples** : Vous pouvez être connecté sur plusieurs appareils
- **Déconnexion automatique** : Après 8 heures d'inactivité
- **Déconnexion manuelle** : Menu utilisateur → "Déconnexion"

## ⚖️ Utilisation des Pesées

### Création d'une Nouvelle Pesée

1. **Cliquer sur "Nouvelle Pesée"** dans le menu principal
2. **Sélectionner le véhicule** :
   - Rechercher dans la liste
   - Ou créer un nouveau véhicule
3. **Saisir les informations** :
   - Chauffeur
   - Produit
   - Destination
   - Motif (si applicable)
4. **Capturer le poids** :
   - Automatique depuis le pont bascule
   - Ou saisie manuelle
5. **Valider la pesée**

### Processus de Pesée Complète

#### Étape 1 : Informations Véhicule
- **Plaque d'immatriculation**
- **Type de véhicule**
- **Chauffeur assigné**
- **Transporteur**

#### Étape 2 : Informations Produit
- **Type de produit**
- **Quantité estimée**
- **Qualité**
- **Origine**

#### Étape 3 : Pesée
- **Poids à vide** (première pesée)
- **Poids chargé** (deuxième pesée)
- **Poids net** (calculé automatiquement)

#### Étape 4 : Validation
- **Vérification des données**
- **Génération du ticket**
- **Impression** (si configuré)

### Modification d'une Pesée

1. **Accéder à l'historique** des pesées
2. **Sélectionner la pesée** à modifier
3. **Cliquer sur "Modifier"**
4. **Apporter les modifications** nécessaires
5. **Sauvegarder** les changements

## 🔌 Mode Offline

### Activation du Mode Offline

#### Automatique
Le mode offline s'active automatiquement quand :
- ❌ **Pas de connexion internet**
- ❌ **Serveur inaccessible**
- ❌ **Problème réseau**

#### Manuel
Vous pouvez forcer le mode offline :
1. **Cliquer sur l'indicateur** de connexion dans le header
2. **Activer "Mode Offline Manuel"**
3. **Confirmer l'activation**

### Utilisation en Mode Offline

#### Fonctionnalités Disponibles
- ✅ **Création de pesées** (stockées localement)
- ✅ **Consultation des données** mises en cache
- ✅ **Modification des pesées** existantes
- ✅ **Génération de tickets** (format local)

#### Fonctionnalités Limitées
- ❌ **Synchronisation en temps réel**
- ❌ **Nouvelles données de référence**
- ❌ **Notifications push**
- ❌ **Rapports en ligne**

### Synchronisation des Données

#### Synchronisation Automatique
- **Détection de connexion** : Synchronisation automatique
- **Intervalle** : Toutes les 5 minutes quand en ligne
- **En arrière-plan** : Sans interruption de votre travail

#### Synchronisation Manuelle
1. **Cliquer sur l'indicateur** de synchronisation
2. **Sélectionner "Synchroniser maintenant"**
3. **Attendre la confirmation** de synchronisation
4. **Vérifier les résultats** dans le rapport

#### Résolution des Conflits
En cas de conflit de données :
1. **Notification automatique** des conflits
2. **Choix de la version** à conserver
3. **Fusion manuelle** si nécessaire
4. **Validation** des modifications

## 📊 Gestion des Données

### Consultation de l'Historique

1. **Accéder au menu "Historique"**
2. **Utiliser les filtres** :
   - Période
   - Véhicule
   - Produit
   - Statut
3. **Exporter les données** si nécessaire

### Recherche Avancée

#### Filtres Disponibles
- **Date** : Période spécifique
- **Véhicule** : Plaque ou type
- **Chauffeur** : Nom ou code
- **Produit** : Type ou qualité
- **Poids** : Fourchette de poids
- **Statut** : Validé, en attente, refusé

#### Tri des Résultats
- **Par date** (croissant/décroissant)
- **Par poids** (croissant/décroissant)
- **Par véhicule** (alphabétique)
- **Par statut** (groupé)

### Export des Données

#### Formats Disponibles
- **PDF** : Tickets et rapports
- **Excel** : Données tabulaires
- **CSV** : Import dans d'autres systèmes

#### Options d'Export
- **Période** : Sélection de dates
- **Filtres** : Critères spécifiques
- **Colonnes** : Champs à inclure
- **Formatage** : Mise en forme

## 🔔 Notifications et Alertes

### Types de Notifications

#### Notifications Système
- **Connexion/Reconnexion**
- **Synchronisation réussie/échouée**
- **Mise à jour disponible**
- **Erreurs système**

#### Notifications Métier
- **Nouvelle pesée** créée
- **Pesée modifiée** par un autre utilisateur
- **Seuil de poids** atteint
- **Anomalie détectée**

### Gestion des Notifications

#### Préférences
1. **Accéder aux paramètres** utilisateur
2. **Section "Notifications"**
3. **Configurer les préférences** :
   - Types de notifications
   - Fréquence
   - Canaux (in-app, email, push)

#### Historique
- **Consultation** des notifications passées
- **Marquage** comme lues/non lues
- **Suppression** des anciennes notifications

## ⚙️ Configuration et Paramètres

### Paramètres Utilisateur

#### Profil Personnel
- **Informations** de contact
- **Photo** de profil
- **Préférences** d'affichage
- **Langue** et fuseau horaire

#### Préférences d'Application
- **Thème** : Clair/Sombre
- **Notifications** : Types et fréquence
- **Mode offline** : Comportement par défaut
- **Export** : Formats préférés

### Paramètres Système

#### Configuration des Sites
- **Informations** du site
- **Ponts bascule** connectés
- **Paramètres** de pesée
- **Utilisateurs** autorisés

#### Paramètres de Sécurité
- **Politique** de mots de passe
- **Durée** des sessions
- **Authentification** 2FA
- **Audit** des connexions

## 🚨 Résolution de Problèmes Courants

### Problèmes de Connexion

#### Application ne se charge pas
1. **Vérifier la connexion** internet
2. **Actualiser** la page (F5)
3. **Vider le cache** du navigateur
4. **Contacter** le support technique

#### Erreurs de synchronisation
1. **Vérifier** la connexion réseau
2. **Réessayer** la synchronisation
3. **Vérifier** l'espace de stockage local
4. **Redémarrer** l'application

### Problèmes de Pesée

#### Pont bascule non détecté
1. **Vérifier** la connexion USB/série
2. **Redémarrer** le pont bascule
3. **Vérifier** les pilotes
4. **Tester** avec un autre appareil

#### Poids incorrect
1. **Vérifier** la calibration du pont
2. **Nettoyer** la surface de pesée
3. **Vérifier** la stabilité
4. **Recalibrer** si nécessaire

### Problèmes de Performance

#### Application lente
1. **Fermer** les autres onglets
2. **Redémarrer** le navigateur
3. **Vider** le cache
4. **Vérifier** l'espace disque

#### Synchronisation lente
1. **Vérifier** la qualité de connexion
2. **Réduire** la taille des données
3. **Synchroniser** par petits lots
4. **Contacter** l'administrateur

## 📞 Support et Aide

### Ressources d'Aide

#### Documentation
- **Guide utilisateur** (ce document)
- **FAQ** (Foire Aux Questions)
- **Tutoriels vidéo**
- **Base de connaissances**

#### Support Technique
- **Email** : support@pontbascule.com
- **Téléphone** : +33 1 23 45 67 89
- **Chat** en ligne (heures ouvrables)
- **Ticket** de support

### Formation

#### Sessions de Formation
- **Formation initiale** : 2 heures
- **Formation avancée** : 1 heure
- **Formation administrateur** : 4 heures
- **Formation personnalisée** : Sur demande

#### Ressources de Formation
- **Manuels** utilisateur
- **Vidéos** de démonstration
- **Simulateur** d'application
- **Tests** de compétence

## 🔄 Mises à Jour

### Mises à Jour Automatiques

#### PWA
- **Mise à jour** automatique en arrière-plan
- **Notification** de nouvelle version
- **Redémarrage** requis pour appliquer

#### Données
- **Synchronisation** des données de référence
- **Mise à jour** des configurations
- **Sauvegarde** automatique

### Mises à Jour Manuelles

#### Application Web
1. **Actualiser** la page (Ctrl+F5)
2. **Vider** le cache si nécessaire
3. **Redémarrer** le navigateur

#### Données de Référence
1. **Forcer** la synchronisation
2. **Vérifier** les nouvelles données
3. **Valider** la cohérence

---

*Ce guide est régulièrement mis à jour pour refléter les nouvelles fonctionnalités de l'application.*
