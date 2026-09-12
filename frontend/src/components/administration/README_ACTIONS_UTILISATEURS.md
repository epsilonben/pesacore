# Actions Utilisateur - UsersPage.tsx

## Vue d'ensemble

Ce document décrit toutes les actions disponibles pour gérer les utilisateurs dans la page `UsersPage.tsx`, incluant les nouvelles fonctionnalités ajoutées pour une gestion complète des comptes utilisateur.

## 🚀 Actions Disponibles

### 1. Actions de Base

#### **Voir les détails**
- **Icône** : 👁️ (EyeIcon)
- **Action** : Navigation vers la page de détails de l'utilisateur
- **Route** : `/administration/user/{id}`
- **Description** : Affiche toutes les informations détaillées de l'utilisateur

#### **Modifier l'utilisateur**
- **Icône** : ✏️ (PencilIcon)
- **Action** : Ouvre le modal d'édition
- **Composant** : `EditUserModal`
- **Fonctionnalités** :
  - Modification des informations de base (nom, email, téléphone)
  - Paramètres de sécurité (langue, statut, 2FA)
  - Validation en temps réel
  - Sauvegarde automatique

### 2. Actions de Sécurité

#### **Bloquer l'utilisateur**
- **Icône** : 🔒 (LockClosedIcon)
- **Action** : Bloque l'accès de l'utilisateur
- **Composant** : `UserActionConfirmModal`
- **Fonctionnalités** :
  - Confirmation obligatoire
  - Saisie de la raison du blocage
  - Avertissement visuel
  - Logs d'audit automatiques

#### **Débloquer l'utilisateur**
- **Icône** : 🔑 (KeyIcon)
- **Action** : Restaure l'accès de l'utilisateur
- **Composant** : `UserActionConfirmModal`
- **Fonctionnalités** :
  - Confirmation obligatoire
  - Raison automatique : "Déblocage manuel"
  - Mise à jour immédiate du statut

#### **Forcer le changement de mot de passe**
- **Icône** : ⏰ (ClockIcon)
- **Action** : Force l'utilisateur à changer son mot de passe
- **Composant** : `UserActionConfirmModal`
- **Fonctionnalités** :
  - Confirmation obligatoire
  - Application immédiate
  - Notification à l'utilisateur

#### **Réinitialiser le mot de passe**
- **Icône** : 🔑 (KeyIcon)
- **Action** : Génère un nouveau mot de passe temporaire
- **Composant** : `ResetPasswordModal`
- **Fonctionnalités** :
  - Génération automatique d'un mot de passe sécurisé
  - Envoi par email à l'utilisateur
  - Expiration automatique après 24h
  - Changement obligatoire à la prochaine connexion

### 3. Actions de Gestion des Sites

#### **Gérer les assignations**
- **Icône** : 📍 (MapPinIcon)
- **Action** : Ouvre le modal de gestion des assignations
- **Composant** : `UserSiteRolesModal`
- **Fonctionnalités** :
  - Vue d'ensemble des sites assignés
  - Ajout de nouvelles assignations
  - Modification des rôles existants
  - Gestion des sessions temporaires/permanentes

#### **Rôles par site**
- **Icône** : 🛡️ (ShieldCheckIcon)
- **Action** : Ouvre le modal de gestion des rôles par site
- **Composant** : `UserSiteRolesModal`
- **Fonctionnalités** :
  - Attribution de rôles spécifiques par site
  - Définition du site par défaut
  - Gestion des permissions granulaires
  - Historique des modifications

### 4. Actions de Session

#### **Gérer les sessions**
- **Icône** : 📅 (CalendarIcon)
- **Action** : Navigation vers la gestion des sessions
- **Route** : `/administration/user/{id}/sessions`
- **Fonctionnalités** :
  - Vue des sessions actives
  - Gestion des sessions temporaires
  - Historique des connexions
  - Déconnexion forcée

### 5. Actions Destructives

#### **Supprimer l'utilisateur**
- **Icône** : 🗑️ (TrashIcon)
- **Action** : Suppression définitive du compte
- **Composant** : `UserActionConfirmModal`
- **Fonctionnalités** :
  - Confirmation obligatoire avec avertissement
  - Vérification des dépendances
  - Suppression en cascade des données associées
  - Logs d'audit complets

## 🔧 Composants Utilisés

### 1. EditUserModal
- **Fichier** : `EditUserModal.tsx`
- **CSS** : `EditUserModal.css`
- **Fonctionnalités** :
  - Formulaire d'édition complet
  - Validation en temps réel
  - Interface responsive
  - Animations fluides

### 2. UserActionConfirmModal
- **Fichier** : `UserActionConfirmModal.tsx`
- **Fonctionnalités** :
  - Confirmation pour toutes les actions critiques
  - Interface adaptée selon l'action
  - Avertissements visuels
  - Gestion des états de chargement

### 3. UserSiteRolesModal
- **Fichier** : `UserSiteRolesModal.tsx`
- **Fonctionnalités** :
  - Gestion complète des assignations site/rôle
  - Interface intuitive pour l'ajout/modification
  - Gestion des sessions temporaires
  - Définition du site par défaut

### 4. ResetPasswordModal
- **Fichier** : `ResetPasswordModal.tsx`
- **Fonctionnalités** :
  - Processus de réinitialisation sécurisé
  - Confirmation avec détails de l'opération
  - Interface de confirmation post-réinitialisation
  - Informations sur les étapes suivantes

## 📱 Interface Utilisateur

### Menu d'Actions
- **Accès** : Bouton "..." (EllipsisVerticalIcon) sur chaque ligne utilisateur
- **Organisation** : Actions groupées par catégorie
- **Responsive** : Adaptation automatique sur mobile
- **Accessibilité** : Tooltips et labels explicites

### États Visuels
- **Chargement** : Spinners et états désactivés
- **Succès** : Messages de confirmation avec icônes
- **Erreurs** : Messages d'erreur explicites
- **Avertissements** : Couleurs et icônes appropriées

## 🔒 Sécurité et Validation

### Confirmation Obligatoire
- **Actions critiques** : Blocage, déblocage, suppression
- **Double validation** : Interface + confirmation
- **Avertissements visuels** : Couleurs et icônes d'alerte
- **Logs d'audit** : Traçabilité complète des actions

### Validation des Données
- **Côté client** : Validation en temps réel
- **Côté serveur** : Vérification des permissions
- **Gestion des erreurs** : Messages explicites
- **Rollback automatique** : En cas d'échec

## 📊 Gestion des États

### États Locaux
```typescript
const [showEditModal, setShowEditModal] = useState(false);
const [showSiteRolesModal, setShowSiteRolesModal] = useState(false);
const [showResetPasswordModal, setShowResetPasswordModal] = useState(false);
const [showConfirmModal, setShowConfirmModal] = useState(false);
const [confirmAction, setConfirmAction] = useState<'block' | 'unblock' | 'force-password-change' | 'delete'>('block');
```

### Gestion des Actions
```typescript
const handleCriticalAction = async () => {
  // Logique centralisée pour toutes les actions critiques
};

const openConfirmModal = (user: User, action: ActionType) => {
  // Ouverture standardisée des modals de confirmation
};
```

## 🧪 Tests et Validation

### Scénarios de Test Recommandés

1. **Actions de base**
   - Édition d'un utilisateur
   - Validation des champs
   - Sauvegarde des modifications

2. **Actions de sécurité**
   - Blocage/déblocage d'utilisateur
   - Réinitialisation de mot de passe
   - Forçage du changement de mot de passe

3. **Gestion des sites**
   - Ajout d'assignations
   - Modification des rôles
   - Définition du site par défaut

4. **Actions destructives**
   - Suppression d'utilisateur
   - Confirmations obligatoires
   - Gestion des erreurs

### Données de Test
```typescript
const testUser: User = {
  id: '1',
  username: 'testuser',
  email: 'test@example.com',
  name: 'Utilisateur Test',
  phone: '+22501234567',
  locale: 'fr',
  is_blocked: false,
  must_change_password: false,
  twofa_enabled: false,
  created_at: new Date().toISOString(),
  updated_at: new Date().toISOString()
};
```

## 🚀 Utilisation

### 1. Accès aux Actions
1. Naviguer vers la page des utilisateurs
2. Cliquer sur le bouton "..." d'un utilisateur
3. Sélectionner l'action souhaitée dans le menu

### 2. Workflow Typique
1. **Édition** : Modifier les informations utilisateur
2. **Assignation** : Attribuer des rôles par site
3. **Sécurité** : Gérer les accès et permissions
4. **Maintenance** : Réinitialiser les mots de passe

### 3. Bonnes Pratiques
- **Confirmation** : Toujours confirmer les actions critiques
- **Documentation** : Noter les raisons des actions
- **Audit** : Vérifier les logs d'audit régulièrement
- **Test** : Tester sur des comptes de test avant production

## 🔧 Maintenance et Débogage

### Problèmes Courants
1. **Permissions** : Vérifier les droits d'administration
2. **Validation** : Contrôler les données d'entrée
3. **API** : Vérifier la connectivité backend
4. **État** : Contrôler la synchronisation des états

### Outils de Débogage
- **Console** : Logs détaillés pour chaque action
- **Network** : Vérification des appels API
- **État** : Inspection des états React
- **Validation** : Messages d'erreur explicites

## 📚 Ressources

### Documentation Associée
- `README_EDIT_USER.md` : Composants d'édition
- `UserService.ts` : Service utilisateur
- `UserAssignmentsService.ts` : Service des assignations

### Composants Externes
- `Dialog` : Modal de base
- `Toast` : Notifications utilisateur
- `Heroicons` : Icônes et illustrations

## 🎯 Roadmap

### Fonctionnalités Futures
1. **Bulk Actions** : Actions en lot sur plusieurs utilisateurs
2. **Templates** : Modèles d'assignation prédéfinis
3. **Workflows** : Processus d'approbation automatisés
4. **Analytics** : Statistiques d'utilisation et d'activité

### Améliorations Techniques
1. **Performance** : Optimisation des requêtes
2. **Cache** : Mise en cache des données
3. **Offline** : Support hors ligne
4. **PWA** : Application web progressive
