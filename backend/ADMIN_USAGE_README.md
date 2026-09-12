# Guide d'utilisation de l'Interface d'Administration Django

## 🚀 Accès à l'Administration

L'interface d'administration Django est accessible à l'adresse :
```
http://localhost:8000/admin/
```

### 🔐 Connexion
- **URL** : `http://localhost:8000/admin/`
- **Utilisateur** : Votre nom d'utilisateur Django
- **Mot de passe** : Votre mot de passe Django

## 📋 Modules Administrables

### 1. 🏢 Tenants (Organisations)
**Chemin** : Administration > Sitesmgmt > Tenants

**Fonctionnalités** :
- ✅ Créer, modifier, supprimer des tenants
- ✅ Activer/désactiver des tenants
- ✅ Bloquer/débloquer des tenants
- ✅ Gérer les informations de base (nom, code)

**Actions disponibles** :
- Activer les tenants sélectionnés
- Désactiver les tenants sélectionnés
- Bloquer les tenants sélectionnés
- Débloquer les tenants sélectionnés

### 2. 🏭 Sites
**Chemin** : Administration > Sitesmgmt > Sites

**Fonctionnalités** :
- ✅ Créer, modifier, supprimer des sites
- ✅ Associer des sites à des tenants
- ✅ Configurer les paramètres spécifiques au site
- ✅ Gérer le statut actif/bloqué

**Actions disponibles** :
- Activer les sites sélectionnés
- Désactiver les sites sélectionnés
- Bloquer les sites sélectionnés
- Débloquer les sites sélectionnés

### 3. 🏗️ Ponts Bascule
**Chemin** : Administration > Pont Bascule > Ponts Bascule

**Fonctionnalités** :
- ✅ Créer, modifier, supprimer des ponts bascule
- ✅ Configurer les paramètres techniques
- ✅ Gérer les configurations réseau et agent
- ✅ Configurer la sécurité et les clés API

**Actions disponibles** :
- Activer les ponts bascule sélectionnés
- Désactiver les ponts bascule sélectionnés
- Mettre en maintenance
- Réinitialiser les clés API

**Sections de configuration** :
- **Informations de base** : Nom, tenant, site, localisation
- **Statut et configuration** : Statut, pont par défaut, URL WebSocket, port
- **Configuration de la balance** : Unité, précision, seuil de stabilité
- **Configuration de reconnexion** : Tentatives, délais
- **Configuration réseau** : IP, sous-réseau, passerelle, DNS
- **Informations de l'agent** : IP locale, MAC, hostname, OS
- **Sécurité** : Clés API, origines autorisées, authentification
- **Calibration** : Dernière calibration, prochaine calibration

### 4. 👥 Utilisateurs
**Chemin** : Administration > Accounts > Users

**Fonctionnalités** :
- ✅ Créer, modifier, supprimer des utilisateurs
- ✅ Gérer les permissions et rôles
- ✅ Assigner des sites par défaut
- ✅ Gérer l'état actif/inactif

### 5. 🔗 Assignations Utilisateur-Site
**Chemin** : Administration > Sitesmgmt > User sites

**Fonctionnalités** :
- ✅ Assigner des utilisateurs à des sites
- ✅ Définir des rôles sur les sites
- ✅ Gérer les sites par défaut
- ✅ Suivre les affectations

### 6. ⚖️ Système de Pesée
**Chemin** : Administration > Weighing

**Modèles disponibles** :
- **WeighingTicket** : Tickets de pesée
- **Camion** : Gestion des camions
- **Remorque** : Gestion des remorques
- **Transporteur** : Gestion des transporteurs
- **Client** : Gestion des clients
- **Chauffeur** : Gestion des chauffeurs
- **Exportateur** : Gestion des exportateurs
- **Produit** : Gestion des produits
- **Conditionnement** : Gestion des conditionnements
- **Fournisseur** : Gestion des fournisseurs
- **WeighingWorkflow** : Workflows de pesée
- **WeighingAnalysis** : Analyses de qualité
- **WeighingStep** : Étapes des workflows

## 🛠️ Fonctionnalités Avancées

### Filtres et Recherche
- **Filtres** : Utilisez les filtres dans la liste pour affiner les résultats
- **Recherche** : Utilisez la barre de recherche pour trouver rapidement des éléments
- **Tri** : Cliquez sur les en-têtes de colonnes pour trier

### Actions en Lot
- Sélectionnez plusieurs éléments avec les cases à cocher
- Utilisez le menu déroulant "Actions" pour appliquer des opérations en lot

### Validation des Données
- L'interface valide automatiquement les données saisies
- Les erreurs sont affichées clairement avec des messages d'aide
- Certains champs sont en lecture seule pour maintenir l'intégrité

### Audit et Traçabilité
- Tous les changements sont tracés avec l'utilisateur et la date
- Les champs de création et modification sont automatiquement remplis
- L'historique des modifications est conservé

## 🔒 Sécurité et Permissions

### Niveaux d'Accès
- **Superuser** : Accès complet à tous les modules
- **Staff** : Accès limité selon les permissions
- **Utilisateur standard** : Pas d'accès à l'admin

### Restrictions
- Certains champs sensibles sont masqués pour les utilisateurs non-superuser
- Les actions de suppression sont limitées pour les éléments actifs
- Les clés API et informations de sécurité sont protégées

## 📱 Interface Responsive

L'interface d'administration est conçue pour être utilisable sur :
- 🖥️ **Ordinateurs de bureau** : Interface complète avec toutes les fonctionnalités
- 📱 **Tablettes** : Interface adaptée avec navigation tactile
- 📱 **Smartphones** : Interface mobile optimisée

## 🚨 Dépannage

### Problèmes Courants

1. **Erreur de connexion** :
   - Vérifiez vos identifiants
   - Assurez-vous que votre compte est actif
   - Contactez l'administrateur système

2. **Accès refusé** :
   - Vérifiez vos permissions
   - Demandez l'élévation de vos droits si nécessaire

3. **Erreurs de validation** :
   - Lisez attentivement les messages d'erreur
   - Vérifiez le format des données saisies
   - Consultez l'aide contextuelle des champs

### Support
Pour toute question ou problème :
- Consultez la documentation technique
- Contactez l'équipe de développement
- Vérifiez les logs du système

## 📚 Ressources Supplémentaires

- **Documentation Django** : https://docs.djangoproject.com/
- **Guide d'administration Django** : https://docs.djangoproject.com/en/stable/ref/contrib/admin/
- **Documentation du projet** : Consultez les fichiers README dans chaque application
