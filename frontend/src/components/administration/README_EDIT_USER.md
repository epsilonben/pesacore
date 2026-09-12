# Composants d'Édition d'Utilisateur

## Vue d'ensemble

Ce module fournit une interface complète pour l'édition des utilisateurs dans l'application d'administration, incluant :

- **EditUserModal** : Modal principal pour modifier les informations utilisateur
- **UserActionConfirmModal** : Modal de confirmation pour les actions critiques
- Styles CSS personnalisés pour une expérience utilisateur optimale

## Composants

### 1. EditUserModal

Modal principal pour l'édition des informations utilisateur.

#### Props

```typescript
interface EditUserModalProps {
  isOpen: boolean;                    // Contrôle la visibilité du modal
  onClose: () => void;               // Fonction appelée à la fermeture
  onSave: (userData: Partial<User>) => Promise<void>; // Sauvegarde des données
  user: User | null;                 // Utilisateur à modifier
  roles: Role[];                     // Liste des rôles disponibles
  loading?: boolean;                 // État de chargement
}
```

#### Fonctionnalités

- **Informations de base** : username, nom complet, email, téléphone
- **Paramètres de sécurité** : langue, statut bloqué, changement de mot de passe forcé, 2FA
- **Informations système** : dates de création/connexion, statut actuel (lecture seule)
- **Validation en temps réel** avec messages d'erreur
- **Interface responsive** adaptée mobile/desktop

#### Utilisation

```tsx
import EditUserModal from '../components/administration/EditUserModal';

const [showEditModal, setShowEditModal] = useState(false);
const [selectedUser, setSelectedUser] = useState<User | null>(null);

const handleSaveUser = async (userData: Partial<User>) => {
  try {
    await userService.updateUser(selectedUser.id, userData);
    showSuccess('Utilisateur modifié avec succès');
    loadUsers(); // Recharger la liste
  } catch (error) {
    showError('Erreur lors de la modification', error.message);
  }
};

<EditUserModal
  isOpen={showEditModal}
  onClose={() => setShowEditModal(false)}
  onSave={handleSaveUser}
  user={selectedUser}
  roles={roles}
  loading={isLoading}
/>
```

### 2. UserActionConfirmModal

Modal de confirmation pour les actions critiques sur les utilisateurs.

#### Props

```typescript
interface UserActionConfirmModalProps {
  isOpen: boolean;
  onClose: () => void;
  onConfirm: () => Promise<void>;
  user: any;
  action: 'block' | 'unblock' | 'force-password-change' | 'delete';
  loading?: boolean;
}
```

#### Actions supportées

- **block** : Bloquer un utilisateur
- **unblock** : Débloquer un utilisateur  
- **force-password-change** : Forcer le changement de mot de passe
- **delete** : Supprimer un utilisateur

#### Utilisation

```tsx
import UserActionConfirmModal from '../components/administration/UserActionConfirmModal';

const [showConfirmModal, setShowConfirmModal] = useState(false);
const [confirmAction, setConfirmAction] = useState<'block' | 'unblock' | 'force-password-change' | 'delete'>('block');

const handleConfirmAction = async () => {
  try {
    switch (confirmAction) {
      case 'block':
        await userService.blockUser(selectedUser.id, blockReason);
        break;
      case 'unblock':
        await userService.unblockUser(selectedUser.id);
        break;
      // ... autres actions
    }
    showSuccess('Action effectuée avec succès');
    loadUsers();
  } catch (error) {
    showError('Erreur lors de l\'action', error.message);
  }
};

<UserActionConfirmModal
  isOpen={showConfirmModal}
  onClose={() => setShowConfirmModal(false)}
  onConfirm={handleConfirmAction}
  user={selectedUser}
  action={confirmAction}
  loading={isLoading}
/>
```

## Styles CSS

### Classes principales

- `.edit-user-modal` : Conteneur principal du modal
- `.form-section` : Sections du formulaire
- `.input-group` : Groupe d'inputs avec icônes
- `.checkbox-group` : Groupe de checkboxes
- `.status-badge` : Badge de statut utilisateur

### Animations

- **slideIn** : Animation d'entrée du modal
- **fadeIn** : Animation des messages d'erreur
- **spin** : Spinner de chargement

### Responsive

- Adaptation automatique sur mobile
- Grille flexible selon la taille d'écran
- Boutons empilés sur petits écrans

## Intégration dans UsersPage

### 1. Import des composants

```tsx
import EditUserModal from '../components/administration/EditUserModal';
import UserActionConfirmModal from '../components/administration/UserActionConfirmModal';
```

### 2. État du modal

```tsx
const [showEditModal, setShowEditModal] = useState(false);
const [showConfirmModal, setShowConfirmModal] = useState(false);
const [confirmAction, setConfirmAction] = useState<'block' | 'unblock' | 'force-password-change' | 'delete'>('block');
```

### 3. Gestion des actions

```tsx
const handleEditUser = (user: User) => {
  setSelectedUser(user);
  setShowEditModal(true);
};

const handleBlockUser = (user: User) => {
  setSelectedUser(user);
  setConfirmAction('block');
  setShowConfirmModal(true);
};
```

### 4. Rendu des modals

```tsx
{/* Modal d'édition */}
<EditUserModal
  isOpen={showEditModal}
  onClose={() => {
    setShowEditModal(false);
    setSelectedUser(null);
  }}
  onSave={handleSaveUser}
  user={selectedUser}
  roles={roles}
  loading={isLoading}
/>

{/* Modal de confirmation */}
<UserActionConfirmModal
  isOpen={showConfirmModal}
  onClose={() => {
    setShowConfirmModal(false);
    setSelectedUser(null);
  }}
  onConfirm={handleConfirmAction}
  user={selectedUser}
  action={confirmAction}
  loading={isLoading}
/>
```

## Validation des données

### Règles de validation

- **Username** : Requis, minimum 3 caractères
- **Nom complet** : Requis
- **Email** : Format valide si fourni
- **Téléphone** : Format international si fourni

### Gestion des erreurs

- Affichage en temps réel des erreurs
- Styles visuels pour les champs invalides
- Messages d'erreur explicites
- Effacement automatique des erreurs lors de la correction

## Sécurité

### Actions critiques

- Confirmation obligatoire pour le blocage/déblocage
- Avertissements visuels pour les actions destructives
- Logs d'audit automatiques (côté backend)

### Permissions

- Vérification des droits d'administration
- Validation côté client et serveur
- Gestion des erreurs d'autorisation

## Tests

### Scénarios de test

1. **Édition basique** : Modifier nom, email, téléphone
2. **Paramètres de sécurité** : Changer langue, statut, 2FA
3. **Validation** : Tester les règles de validation
4. **Actions critiques** : Tester les confirmations
5. **Responsive** : Tester sur différentes tailles d'écran

### Données de test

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

## Maintenance

### Mise à jour des composants

- Vérifier la compatibilité avec les nouvelles versions de React
- Maintenir la cohérence avec le design system
- Tester les nouvelles fonctionnalités

### Débogage

- Utiliser les outils de développement du navigateur
- Vérifier les logs de la console
- Tester les différents états du composant

## Support

Pour toute question ou problème :

1. Vérifier la documentation des composants
2. Consulter les logs de la console
3. Tester avec des données simples
4. Contacter l'équipe de développement
