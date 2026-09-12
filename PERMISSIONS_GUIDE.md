# Guide d'utilisation du système de permissions

## Vue d'ensemble

Le système de permissions de Pesacore permet de contrôler l'accès aux fonctionnalités de l'application selon les rôles et permissions des utilisateurs.

## Architecture

### Backend (Django)

#### Modèles
- **Permission** : Définit une permission spécifique (ex: `user_management.view`)
- **Role** : Groupe de permissions (ex: `superviseur`, `operateur_pesee`)
- **RolePermission** : Liaison entre un rôle et une permission avec un niveau d'accès
- **UserRole** : Assignation d'un rôle à un utilisateur
- **PermissionLog** : Journal des actions liées aux permissions

#### Niveaux d'accès
- **READ** : Lecture seule
- **WRITE** : Lecture et écriture
- **DELETE** : Lecture, écriture et suppression
- **ADMIN** : Tous les droits

### Frontend (React)

#### Services
- **permissionService** : Service principal pour la gestion des permissions
- **PermissionGuard** : Composant de protection des routes/composants
- **usePermissions** : Hook pour utiliser les permissions dans les composants

## Utilisation

### 1. Génération des permissions et rôles

```bash
# Générer toutes les permissions et rôles
docker-compose exec web python manage.py generate_permissions

# Réinitialiser et regénérer
docker-compose exec web python manage.py generate_permissions --reset
```

### 2. Assignation de rôles aux utilisateurs

```bash
# Lister les rôles disponibles
docker-compose exec web python manage.py assign_roles --list-roles

# Lister les utilisateurs
docker-compose exec web python manage.py assign_roles --list-users

# Assigner un rôle à un utilisateur
docker-compose exec web python manage.py assign_roles --username admin --role admin_system
```

### 3. Utilisation côté frontend

#### Protection de composants

```tsx
import { PermissionGuard, PERMISSIONS } from '../components/common/PermissionGuard';

// Protection simple
<PermissionGuard permission={PERMISSIONS.USER_MANAGEMENT_VIEW}>
  <UserManagementComponent />
</PermissionGuard>

// Protection avec fallback
<PermissionGuard 
  permission={PERMISSIONS.USER_MANAGEMENT_EDIT}
  fallback={<div>Accès refusé</div>}
>
  <EditButton />
</PermissionGuard>

// Protection avec plusieurs permissions
<PermissionGuard 
  permissions={[PERMISSIONS.USER_MANAGEMENT_VIEW, PERMISSIONS.USER_MANAGEMENT_EDIT]}
  requireAll={true}
>
  <AdminPanel />
</PermissionGuard>
```

#### Utilisation du hook usePermissions

```tsx
import { usePermissions, PERMISSIONS } from '../components/common/PermissionGuard';

const MyComponent = () => {
  const { 
    hasPermission, 
    hasAnyPermission, 
    hasRole, 
    getUserRoles,
    getUserPermissions 
  } = usePermissions();

  // Vérifier une permission
  if (hasPermission(PERMISSIONS.USER_MANAGEMENT_VIEW)) {
    // Afficher le contenu
  }

  // Vérifier plusieurs permissions
  if (hasAnyPermission([PERMISSIONS.WEIGHING_VIEW, PERMISSIONS.STOCK_VIEW])) {
    // Afficher le contenu
  }

  // Vérifier un rôle
  if (hasRole('admin_system')) {
    // Afficher le contenu admin
  }

  return (
    <div>
      {/* Contenu du composant */}
    </div>
  );
};
```

#### Widgets basés sur les permissions

```tsx
import { UserManagementWidget, WeighingWidget } from '../components/dashboard/PermissionBasedWidget';

// Widget qui s'affiche seulement si l'utilisateur a la permission
<UserManagementWidget title="Gestion des Utilisateurs">
  <div>Contenu du widget</div>
</UserManagementWidget>

<WeighingWidget title="Pesées">
  <div>Contenu du widget</div>
</WeighingWidget>
```

### 4. Rôles prédéfinis

#### Admin Système
- Toutes les permissions
- Accès complet à l'application

#### Superviseur
- Gestion des pesées
- Contrôle qualité
- Génération de tickets
- Gestion du stock
- Statistiques et rapports

#### Opérateur Pesée
- Création et modification des pesées
- Génération de tickets
- Consultation des statistiques

#### Contrôleur Qualité
- Analyse qualité
- Approbation/rejet des analyses
- Génération de tickets

#### Gestionnaire Stock
- Gestion complète du stock
- Mouvements de stock
- Statistiques

#### Commercial
- Consultation des statistiques
- Export de données

#### Finance
- Consultation des statistiques
- Export de données

#### Technicien
- Configuration système
- Maintenance

#### Auditeur
- Consultation en lecture seule
- Logs et rapports d'audit

### 5. Permissions disponibles

#### Gestion des utilisateurs
- `user_management.view` : Voir les utilisateurs
- `user_management.create` : Créer des utilisateurs
- `user_management.edit` : Modifier les utilisateurs
- `user_management.delete` : Supprimer les utilisateurs
- `user_management.assign_roles` : Assigner des rôles

#### Pesée
- `weighing.view` : Voir les pesées
- `weighing.create` : Créer des pesées
- `weighing.edit` : Modifier les pesées
- `weighing.delete` : Supprimer les pesées
- `weighing.cancel` : Annuler des pesées
- `weighing.complete` : Finaliser des pesées

#### Analyse qualité
- `quality_analysis.view` : Voir les analyses
- `quality_analysis.create` : Créer des analyses
- `quality_analysis.edit` : Modifier les analyses
- `quality_analysis.approve` : Approuver les analyses
- `quality_analysis.reject` : Rejeter les analyses

#### Gestion du stock
- `stock.view` : Voir le stock
- `stock.create` : Créer des entrées
- `stock.edit` : Modifier le stock
- `stock.delete` : Supprimer des entrées
- `stock.manage_movements` : Gérer les mouvements
- `stock.manage_warehouses` : Gérer les entrepôts

#### Statistiques et rapports
- `statistics.view` : Voir les statistiques
- `statistics.export` : Exporter les données
- `statistics.advanced` : Statistiques avancées

#### Export
- `export.excel` : Export Excel
- `export.pdf` : Export PDF
- `export.csv` : Export CSV

#### Audit
- `audit.view` : Voir les logs
- `audit.logs` : Consulter les logs
- `audit.reports` : Rapports d'audit

### 6. Exemples d'utilisation avancée

#### Navigation conditionnelle

```tsx
import { ProtectedNavItem, AdminNavItem, WeighingNavItem } from '../components/common/ProtectedNavItem';

// Navigation protégée
<ProtectedNavItem permission={PERMISSIONS.USER_MANAGEMENT_VIEW}>
  <NavLink to="/users">Utilisateurs</NavLink>
</ProtectedNavItem>

// Navigation par rôle
<ProtectedNavItem role="admin_system">
  <NavLink to="/admin">Administration</NavLink>
</ProtectedNavItem>

// Navigation avec composants de commodité
<AdminNavItem>
  <NavLink to="/admin">Administration</NavLink>
</AdminNavItem>

<WeighingNavItem>
  <NavLink to="/weighing">Pesées</NavLink>
</WeighingNavItem>
```

#### Boutons conditionnels

```tsx
const UserActions = ({ user }) => {
  const { hasPermission } = usePermissions();

  return (
    <div className="user-actions">
      {hasPermission(PERMISSIONS.USER_MANAGEMENT_EDIT) && (
        <button onClick={() => editUser(user.id)}>
          Modifier
        </button>
      )}
      
      {hasPermission(PERMISSIONS.USER_MANAGEMENT_DELETE) && (
        <button onClick={() => deleteUser(user.id)}>
          Supprimer
        </button>
      )}
      
      {hasPermission(PERMISSIONS.USER_MANAGEMENT_ASSIGN_ROLES) && (
        <button onClick={() => assignRole(user.id)}>
          Assigner un rôle
        </button>
      )}
    </div>
  );
};
```

#### Tableaux de bord dynamiques

```tsx
const Dashboard = () => {
  const { hasPermission, hasAnyPermission } = usePermissions();

  return (
    <div className="dashboard">
      {hasPermission(PERMISSIONS.USER_MANAGEMENT_VIEW) && (
        <UserManagementWidget title="Utilisateurs">
          <UserStats />
        </UserManagementWidget>
      )}
      
      {hasPermission(PERMISSIONS.WEIGHING_VIEW) && (
        <WeighingWidget title="Pesées">
          <WeighingStats />
        </WeighingWidget>
      )}
      
      {hasAnyPermission([PERMISSIONS.STATISTICS_VIEW, PERMISSIONS.STOCK_VIEW]) && (
        <div className="combined-widget">
          <StatisticsWidget title="Statistiques" />
          <StockWidget title="Stock" />
        </div>
      )}
    </div>
  );
};
```

## Bonnes pratiques

1. **Utilisez des permissions granulaires** : Créez des permissions spécifiques pour chaque action
2. **Groupez les permissions par rôles** : Assignez des permissions cohérentes à chaque rôle
3. **Protégez les actions sensibles** : Utilisez des permissions de niveau ADMIN pour les actions critiques
4. **Testez les permissions** : Vérifiez que les permissions fonctionnent correctement
5. **Documentez les rôles** : Maintenez une documentation claire des rôles et permissions
6. **Auditez les changements** : Utilisez les logs de permissions pour tracer les modifications

## Dépannage

### Problèmes courants

1. **Permissions non chargées** : Vérifiez que `permissionService.initializeUserPermissions()` est appelé
2. **Rôles non assignés** : Utilisez la commande `assign_roles` pour assigner des rôles
3. **Permissions manquantes** : Régénérez les permissions avec `generate_permissions`
4. **Cache des permissions** : Utilisez `permissionService.refreshUserPermissions()` pour recharger

### Commandes utiles

```bash
# Vérifier les permissions d'un utilisateur
docker-compose exec web python manage.py shell
>>> from weighing.permissions import PermissionManager
>>> from django.contrib.auth import get_user_model
>>> User = get_user_model()
>>> user = User.objects.get(username='admin')
>>> PermissionManager.get_user_permissions(user)

# Lister tous les rôles et leurs permissions
docker-compose exec web python manage.py shell
>>> from weighing.models import Role
>>> for role in Role.objects.all():
...     print(f"{role.name}: {role.permissions.count()} permissions")
```

## Conclusion

Le système de permissions de Pesacore offre une solution complète et flexible pour la gestion des accès. Il permet de contrôler finement les fonctionnalités accessibles à chaque utilisateur selon son rôle et ses permissions.
