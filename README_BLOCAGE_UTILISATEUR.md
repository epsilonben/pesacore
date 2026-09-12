# 🔒 Fonctionnalité de Blocage d'Utilisateur

## Vue d'ensemble

La fonctionnalité de blocage d'utilisateur permet aux administrateurs de suspendre temporairement ou définitivement l'accès d'un utilisateur à l'application. Cette action est critique et nécessite une justification appropriée.

## ✨ Fonctionnalités

### 1. **Motifs Prédéfinis**
Le système propose une liste de motifs prédéfinis couvrant les cas les plus courants :

#### 🔐 **Sécurité et Accès**
- Tentative d'accès non autorisé
- Violation de la politique de sécurité
- Utilisation d'identifiants compromis
- Tentative de connexion suspecte

#### ⚠️ **Comportement Inapproprié**
- Utilisation abusive du système
- Violation des règles d'utilisation
- Comportement non professionnel
- Harcèlement ou intimidation

#### 📋 **Conformité et Réglementation**
- Non-respect des procédures internes
- Violation des règles de confidentialité
- Non-conformité aux normes de sécurité
- Manquement aux obligations légales

#### 🔄 **Gestion Administrative**
- Compte temporaire expiré
- Changement de poste ou de service
- Suspension administrative
- Réorganisation des accès
- Investigation en cours
- Formation de sécurité requise
- Audit des accès
- Maintenance du compte

### 2. **Interface Utilisateur**
- **Champ datalist** : Permet de sélectionner un motif prédéfini ou de saisir un motif personnalisé
- **Détails supplémentaires** : Champ optionnel pour ajouter du contexte
- **Validation** : Le motif principal est obligatoire
- **Avertissement visuel** : Indication claire que l'action est critique

### 3. **Expérience Utilisateur**
- **Sélection rapide** : Clic sur un motif prédéfini
- **Personnalisation** : Possibilité de saisir un motif spécifique
- **Guidage** : Placeholders et exemples pour guider l'utilisateur
- **Feedback** : Bouton désactivé tant qu'un motif n'est pas saisi

## 🚀 Utilisation

### **Étape 1 : Accès au Menu d'Actions**
1. Dans la liste des utilisateurs, cliquer sur le bouton "..." (trois points verticaux)
2. Sélectionner "Bloquer l'utilisateur"

### **Étape 2 : Saisie du Motif**
1. **Motif principal** (obligatoire) :
   - Sélectionner un motif dans la liste déroulante, OU
   - Saisir un motif personnalisé
2. **Détails supplémentaires** (optionnel) :
   - Ajouter des informations contextuelles
   - Préciser des dates, incidents, actions requises

### **Étape 3 : Confirmation**
1. Vérifier les informations saisies
2. Cliquer sur "Bloquer l'utilisateur"
3. L'utilisateur est immédiatement bloqué

## 🔧 Configuration Technique

### **Frontend**
- **Composant** : `UsersPage.tsx`
- **État** : `blockReason`, `blockDetails`
- **Validation** : Motif principal obligatoire
- **Interface** : Champ `datalist` HTML5

### **Backend**
- **Endpoint** : `POST /api/v1/users/{id}/block/`
- **Données** : `{ reason: string, description?: string }`
- **Service** : `userService.blockUser()`

### **Base de Données**
- **Table** : `UserSiteAssignment` ou table dédiée
- **Champs** : `reason`, `description`, `blocked_at`, `blocked_by`

## 📊 Audit et Traçabilité

### **Informations Enregistrées**
- **Utilisateur bloqué** : ID, nom, username
- **Administrateur** : ID, nom de l'actionnaire
- **Motif** : Raison principale et détails
- **Horodatage** : Date et heure du blocage
- **Contexte** : Page, action précédente

### **Logs de Sécurité**
- Tentative de blocage
- Blocage réussi
- Tentative de déblocage non autorisée
- Changements de statut

## 🛡️ Sécurité

### **Contrôles d'Accès**
- **Rôle requis** : Administrateur ou superviseur
- **Permissions** : Droit de bloquer des utilisateurs
- **Validation** : Vérification des droits avant action

### **Protection contre les Abus**
- **Justification obligatoire** : Motif requis
- **Traçabilité** : Toutes les actions sont enregistrées
- **Validation** : Contrôle des motifs inappropriés

## 🔄 Déblocage

### **Processus de Déblocage**
1. Accès au menu d'actions de l'utilisateur bloqué
2. Sélection de "Débloquer l'utilisateur"
3. Saisie d'une raison de déblocage
4. Confirmation de l'action

### **Conditions de Déblocage**
- **Autorisation** : Droits d'administration
- **Justification** : Raison du déblocage
- **Validation** : Vérification des conditions

## 📈 Métriques et Rapports

### **Statistiques**
- Nombre de blocages par période
- Motifs les plus fréquents
- Durée moyenne de blocage
- Taux de déblocage

### **Rapports**
- Rapport mensuel des actions de sécurité
- Analyse des tendances de blocage
- Audit des actions administratives

## 🚨 Cas d'Usage

### **Urgence de Sécurité**
- Compromission de compte
- Activité suspecte détectée
- Violation de sécurité

### **Gestion Administrative**
- Changement de poste
- Suspension temporaire
- Formation obligatoire

### **Conformité**
- Audit de sécurité
- Vérification des accès
- Mise en conformité

## 🔮 Évolutions Futures

### **Fonctionnalités Prévues**
- **Blocage temporaire** : Avec date de fin automatique
- **Notifications** : Alertes aux superviseurs
- **Workflow** : Processus d'approbation
- **Intégration** : Avec les systèmes de sécurité

### **Améliorations Techniques**
- **API enrichie** : Plus de métadonnées
- **Webhooks** : Notifications en temps réel
- **Audit avancé** : Traçabilité complète
- **Interface mobile** : Gestion depuis mobile

---

*Cette documentation est maintenue à jour avec les évolutions de la fonctionnalité.*
