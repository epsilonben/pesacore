# Module Utilisateur - Documentation Complète

## 🎯 Vue d'ensemble

Ce module implémente un système complet de gestion des utilisateurs avec authentification à deux facteurs (2FA), gestion multi-sites, rôles et sessions d'accès temporaires/permanentes, conformément aux spécifications demandées.

## 🏗️ Architecture

### Services
- **`userService`** : Service principal pour toutes les opérations utilisateur
- **`sitesService`** : Gestion des sites et multi-tenancy
- **`dashboardService`** : Statistiques et métriques

### Composants UI
- **`CreateUser`** : Formulaire de création d'utilisateur
- **`UserDetail`** : Fiche détaillée utilisateur avec onglets
- **`ActivateAccount`** : Page d'activation de compte

### Composants Communs
- **`StatusBadge`** : Badges de statut avec variantes
- **`Dialog`** : Modals réutilisables
- **`Table`** : Tableaux avec tri et pagination
- **`Form`** : Formulaires avec validation Zod
- **`DatePicker`** : Sélecteur de dates
- **`Toast`** : Notifications toast

## 🔐 Fonctionnalités Principales

### 1. Création d'Utilisateur
- Formulaire admin avec validation complète
- Génération automatique de mot de passe sécurisé
- Envoi d'email d'activation
- Attribution multi-sites avec rôles

### 2. Gestion Multi-Sites & Rôles
- Un utilisateur peut appartenir à plusieurs sites
- Rôles par site (ADMIN, SUPERVISEUR, OPERATEUR)
- Interface pour ajouter/retirer des sites
- Gestion des permissions

### 3. Sessions d'Accès
- **PERMANENTE** : Accès illimité
- **TEMPORAIRE** : Accès avec dates de début/fin
- Désactivation automatique à l'échéance
- Blocage automatique si aucun site actif

### 4. Sécurité & 2FA
- Authentification à deux facteurs (TOTP)
- QR codes pour configuration
- Codes de secours générés automatiquement
- Changement de mot de passe obligatoire au premier login

### 5. Blocage/Déblocage
- Bouton de blocage avec journalisation
- Déblocage administrateur uniquement
- Historique complet des actions

## 📱 Interface Utilisateur

### Design System Tailwind
- **Espacements** : 4/6/8/12 (gap, padding, margin)
- **Arrondis** : rounded-xl/2xl pour les cartes
- **Ombres** : shadow-sm/md pour la profondeur
- **États focus** : focus:ring-2 focus:ring-primary/40

### Composants Stylisés
```tsx
// Boutons primaires
className="inline-flex items-center gap-2 rounded-xl px-4 py-2 font-medium shadow-sm hover:shadow transition"

// Cartes/Panneaux
className="rounded-2xl border bg-white/50 shadow-sm p-6"

// Form inputs
className="rounded-lg border px-3 py-2 focus:ring-2 focus:ring-primary/40 focus:border-primary"
```

### Badges de Statut
- **active** : bg-green-50 text-green-700 ring-green-200
- **blocked** : bg-red-50 text-red-700 ring-red-200
- **temp** : bg-amber-50 text-amber-700 ring-amber-200
- **permanent** : bg-sky-50 text-sky-700 ring-sky-200

## 🔧 Utilisation

### Création d'Utilisateur
```tsx
import { CreateUser } from '../administration';

// Dans votre routeur
<Route path="/admin/users/create" element={<CreateUser />} />
```

### Détail Utilisateur
```tsx
import { UserDetail } from '../administration';

// Dans votre routeur
<Route path="/admin/users/:userId" element={<UserDetail />} />
```

### Activation de Compte
```tsx
import { ActivateAccount } from '../auth';

// Dans votre routeur
<Route path="/activate" element={<ActivateAccount />} />
```

## 📊 Modèles de Données

### Interface Utilisateur
```typescript
interface User {
  id: string;
  email: string;
  name: string;
  phone?: string;
  locale: string;
  is_blocked: boolean;
  must_change_password: boolean;
  twofa_enabled: boolean;
  status: UserStatus;
}
```

### Sessions d'Accès
```typescript
interface UserSiteSession {
  id: string;
  user_id: string;
  site_id: string;
  type: SessionType; // 'PERMANENTE' | 'TEMPORAIRE'
  starts_at?: string;
  ends_at?: string;
  reason?: string;
  is_active: boolean;
}
```

### Rôles et Permissions
```typescript
interface UserSiteRole {
  id: string;
  user_id: string;
  site_id: string;
  role_id: string;
  site: { id: string; code: string; name: string };
  role: { id: string; key: RoleKey; label: string };
}
```

## 🚀 API Endpoints

### Utilisateurs
- `POST /users/` - Créer un utilisateur
- `GET /users/` - Liste des utilisateurs (avec pagination)
- `GET /users/{id}/` - Détail utilisateur
- `PATCH /users/{id}/` - Mettre à jour un utilisateur
- `POST /users/{id}/block` - Bloquer un utilisateur
- `POST /users/{id}/unblock` - Débloquer un utilisateur

### Sites et Rôles
- `POST /users/{id}/sites` - Ajouter un site à un utilisateur
- `DELETE /users/{id}/sites/{siteId}` - Retirer un site
- `GET /roles/` - Liste des rôles disponibles

### Sessions
- `POST /users/{id}/sessions` - Créer une session d'accès
- `PATCH /users/{id}/sessions/{sessionId}` - Mettre à jour une session
- `DELETE /users/{id}/sessions/{sessionId}` - Supprimer une session

### 2FA
- `POST /users/{id}/2fa` - Configurer la 2FA
- `POST /users/{id}/2fa/regenerate-codes` - Régénérer les codes de secours
- `DELETE /users/{id}/2fa` - Désactiver la 2FA

## 🔒 Sécurité

### Authentification
- JWT avec rotation automatique
- Refresh tokens sécurisés
- Invalidation à l'expiration

### 2FA
- TOTP (Time-based One-Time Password)
- QR codes pour configuration facile
- Codes de secours pour récupération
- Validation côté serveur

### Validation
- Schémas Zod pour la validation des données
- Sanitisation des entrées utilisateur
- Protection CSRF pour les formulaires

## 📧 Emails

### Activation de Compte
- Lien signé avec TTL configurable
- Template HTML responsive
- Fallback texte pour compatibilité

### Notifications
- Confirmation de création
- Alertes de sécurité
- Notifications de blocage/déblocage

## 🧪 Tests

### Tests Backend
- Création d'utilisateur
- Activation de compte
- Login et 2FA
- Gestion des sessions
- Expiration automatique
- Blocage/déblocage

### Tests Frontend
- Validation des formulaires
- Navigation entre onglets
- États de chargement
- Gestion des erreurs
- Responsive design

## 📋 Critères d'Acceptation

- ✅ Email d'activation envoyé à la création
- ✅ Changement de mot de passe requis au premier login
- ✅ 2FA activable pendant l'activation
- ✅ Attribution multi-sites avec rôles
- ✅ Sessions temporaires désactivées automatiquement
- ✅ Compte bloqué si plus aucun site actif
- ✅ Déblocage administrateur uniquement
- ✅ Audit log complet des actions sensibles
- ✅ UI Tailwind conforme aux spécifications

## 🚀 Démarrage Rapide

1. **Installer les dépendances**
   ```bash
   npm install clsx tailwind-merge @headlessui/react date-fns
   ```

2. **Importer les composants**
   ```tsx
   import { CreateUser, UserDetail } from '../administration';
   import { ActivateAccount } from '../auth';
   ```

3. **Configurer les routes**
   ```tsx
   <Route path="/admin/users/create" element={<CreateUser />} />
   <Route path="/admin/users/:userId" element={<UserDetail />} />
   <Route path="/activate" element={<ActivateAccount />} />
   ```

4. **Utiliser les services**
   ```tsx
   import userService from '../services/users';
   
   const users = await userService.getUsers();
   ```

## 🔄 Maintenance

### Tâches Planifiées
- Expiration des sessions : toutes les 10 minutes
- Nettoyage des tokens expirés
- Métriques et monitoring

### Logs et Audit
- Journalisation complète des actions
- Traçabilité des modifications
- Alertes de sécurité

## 📚 Ressources

- [Documentation Tailwind CSS](https://tailwindcss.com/docs)
- [Headless UI](https://headlessui.dev/)
- [React Hook Form](https://react-hook-form.com/)
- [Zod Validation](https://zod.dev/)
- [Date-fns](https://date-fns.org/)

---

**Note** : Ce module est conçu pour être extensible et maintenable. Toutes les fonctionnalités respectent les bonnes pratiques de sécurité et d'UX modernes.
