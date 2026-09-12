# Guide du Système de Permissions Multi-Tenant

## 📋 Vue d'ensemble

Le système de permissions de Pesacore est conçu pour gérer l'accès aux ressources de manière granulaire et sécurisée dans un environnement multi-tenant. Il combine les rôles de plateforme, les rôles opérationnels et les permissions granulaires.

## 🏗️ Architecture

### Composants principaux

1. **Permissions** (`weighing.models.Permission`)
   - Codes uniques (ex: `weighing.read`, `user.create`)
   - Catégories et niveaux d'accès
   - Statut actif/inactif

2. **Rôles** (`weighing.models.Role`)
   - Rôles opérationnels (ex: `OPERATOR`, `SITE_ADMIN`)
   - Rôles de plateforme (`platformmgmt.models.PlatformRole`)

3. **Assignations** (`sitesmgmt.models.UserSiteAssignment`)
   - Liaison utilisateur-site-rôle
   - Contexte multi-tenant

4. **Classes de permissions** (`core.permissions`)
   - Vérification des permissions
   - Intégration avec Django REST Framework

## 🔐 Types de Rôles

### Rôles de Plateforme
- **PLATFORM_SUPER_ADMIN** : Administrateur suprême
- **PLATFORM_ADMIN** : Administrateur de plateforme
- **PLATFORM_SUPPORT** : Support technique

### Rôles de Tenant
- **TENANT_OWNER** : Propriétaire du tenant
- **TENANT_ADMIN** : Administrateur du tenant
- **TENANT_MANAGER** : Gestionnaire du tenant

### Rôles Opérationnels
- **SITE_ADMIN** : Administrateur de site
- **SITE_MANAGER** : Gestionnaire de site
- **SITE_SUPERVISOR** : Superviseur de site
- **QUALITY_AGENT** : Agent qualité
- **OPERATOR** : Opérateur
- **VIEWER** : Consultant (lecture seule)

## 🎯 Permissions Granulaires

### Catégories de Permissions

#### Pesée (`WEIGHING`)
- `weighing.read` : Lire les pesées
- `weighing.create` : Créer des pesées
- `weighing.update` : Modifier des pesées
- `weighing.delete` : Supprimer des pesées
- `weighing.cancel` : Annuler des pesées
- `weighing.approve` : Approuver des pesées
- `weighing.reject` : Rejeter des pesées

#### Gestion des Produits (`STOCK_MANAGEMENT`)
- `product.read` : Lire les produits
- `product.create` : Créer des produits
- `product.update` : Modifier des produits
- `product.delete` : Supprimer des produits

#### Gestion des Véhicules (`VEHICLE_MANAGEMENT`)
- `vehicle.read` : Lire les véhicules
- `vehicle.create` : Créer des véhicules
- `vehicle.update` : Modifier des véhicules
- `vehicle.delete` : Supprimer des véhicules

#### Gestion des Utilisateurs (`USER_MANAGEMENT`)
- `user.read` : Lire les utilisateurs
- `user.create` : Créer des utilisateurs
- `user.update` : Modifier des utilisateurs
- `user.delete` : Supprimer des utilisateurs
- `user.assign_roles` : Assigner des rôles

#### Tickets (`TICKET_GENERATION`)
- `ticket.read` : Lire les tickets
- `ticket.create` : Créer des tickets
- `ticket.generate` : Générer des tickets
- `ticket.print` : Imprimer des tickets

#### Export (`EXPORT`)
- `export.excel` : Exporter en Excel
- `export.pdf` : Exporter en PDF

## 🛠️ Utilisation

### 1. Classes de Permissions de Base

```python
from core.permissions import HasPermission, HasAnyPermission, HasAllPermissions

# Permission unique
permission = HasPermission('weighing.read')

# Plusieurs permissions (OR logique)
permission = HasAnyPermission(['weighing.read', 'weighing.create'])

# Plusieurs permissions (AND logique)
permission = HasAllPermissions(['weighing.read', 'weighing.update'])
```

### 2. Permissions Spécialisées

```python
from core.permissions import (
    IsPlatformSuperAdmin, IsTenantOwner, IsSiteAdmin,
    CanManageWeighing, CanManageStock, CanGenerateTickets
)

# Permissions de rôle
permission = IsPlatformSuperAdmin()
permission = IsTenantOwner()
permission = IsSiteAdmin()

# Permissions métier
permission = CanManageWeighing()
permission = CanManageStock()
permission = CanGenerateTickets()
```

### 3. Intégration avec les ViewSets

#### Méthode 1: Permissions par action

```python
from weighing.permissions import WeighingPermissionMixin

class PeseeViewSet(WeighingPermissionMixin, viewsets.ModelViewSet):
    queryset = Pesee.objects.all()
    serializer_class = PeseeSerializer
    
    def get_permissions(self):
        if self.action == 'list':
            permission_classes = [IsAuthenticated, HasPermission('weighing.read')]
        elif self.action == 'create':
            permission_classes = [IsAuthenticated, HasPermission('weighing.create')]
        elif self.action == 'update':
            permission_classes = [IsAuthenticated, HasPermission('weighing.update')]
        else:
            permission_classes = [IsAuthenticated]
        
        return [permission() for permission in permission_classes]
```

#### Méthode 2: Permissions fixes

```python
from weighing.permissions import CanManageProducts

class ProduitViewSet(viewsets.ModelViewSet):
    queryset = Produit.objects.all()
    serializer_class = ProduitSerializer
    permission_classes = [IsAuthenticated, CanManageProducts]
```

#### Méthode 3: Configuration automatique

```python
from core.permission_config import with_permissions

@with_permissions('weighing', 'pesees')
class PeseeViewSet(viewsets.ModelViewSet):
    queryset = Pesee.objects.all()
    serializer_class = PeseeSerializer
```

### 4. Vérification des Permissions dans le Code

```python
from core.permissions import has_permission, get_user_permissions, get_user_roles

# Vérifier une permission spécifique
if has_permission(user, 'weighing.create', tenant_id=tenant.id, site_id=site.id):
    # L'utilisateur peut créer des pesées
    pass

# Récupérer toutes les permissions
permissions = get_user_permissions(user, tenant_id=tenant.id, site_id=site.id)

# Récupérer tous les rôles
roles = get_user_roles(user, tenant_id=tenant.id, site_id=site.id)
```

## 🔧 Configuration

### 1. Création des Permissions

```python
from weighing.models import Permission

# Créer une permission
permission = Permission.objects.create(
    code='weighing.read',
    name='Weighing Read Permission',
    category='WEIGHING',
    access_level='READ',
    is_active=True
)
```

### 2. Création des Rôles

```python
from weighing.models import Role

# Créer un rôle
role = Role.objects.create(
    name='OPERATOR',
    display_name='Opérateur',
    description='Opérateur avec droits limités',
    is_active=True
)
```

### 3. Assignation des Permissions aux Rôles

```python
from weighing.models import RolePermission

# Assigner une permission à un rôle
role_permission = RolePermission.objects.create(
    role=role,
    permission=permission,
    access_level='READ'
)
```

### 4. Assignation des Rôles aux Utilisateurs

```python
from sitesmgmt.models import UserSiteAssignment

# Assigner un rôle à un utilisateur sur un site
assignment = UserSiteAssignment.objects.create(
    user=user,
    site=site,
    role=role,
    is_active=True,
    is_default=True
)
```

## 🧪 Tests

### Exécuter les Tests

```bash
# Tests unitaires
python manage.py test core.tests.test_permissions

# Script de test complet
python test_permissions_system.py
```

### Exemple de Test

```python
from django.test import TestCase
from core.permissions import has_permission

class PermissionTestCase(TestCase):
    def setUp(self):
        # Créer les données de test
        pass
    
    def test_user_has_permission(self):
        # Tester qu'un utilisateur a une permission
        result = has_permission(
            self.user, 
            'weighing.read', 
            tenant_id=self.tenant.id, 
            site_id=self.site.id
        )
        self.assertTrue(result)
```

## 📊 Hiérarchie des Permissions

### Niveaux d'Accès
1. **NONE** : Aucun accès
2. **READ** : Lecture seule
3. **WRITE** : Lecture et écriture
4. **ADMIN** : Administration complète
5. **AUDIT** : Audit (lecture seule)

### Hiérarchie des Rôles

#### Plateforme
```
PLATFORM_SUPER_ADMIN (niveau 0)
├── PLATFORM_ADMIN (niveau 1)
└── PLATFORM_SUPPORT (niveau 2)
```

#### Tenant
```
TENANT_OWNER (niveau 0)
├── TENANT_ADMIN (niveau 1)
└── TENANT_MANAGER (niveau 2)
```

#### Opérationnel
```
SITE_ADMIN (niveau 0)
├── SITE_MANAGER (niveau 1)
├── SITE_SUPERVISOR (niveau 2)
├── QUALITY_AGENT (niveau 2)
├── OPERATOR (niveau 3)
└── VIEWER (niveau 4)
```

## 🔒 Sécurité

### Isolation Multi-Tenant
- Les permissions sont isolées par tenant
- Un utilisateur ne peut accéder qu'aux ressources de ses tenants assignés
- Les rôles de plateforme transcendent l'isolation tenant

### Audit et Traçabilité
- Toutes les actions sont loggées
- Historique des changements de permissions
- Traçabilité des assignations de rôles

### Bonnes Pratiques
1. **Principe du moindre privilège** : Donner le minimum de permissions nécessaires
2. **Séparation des responsabilités** : Distinguer les rôles de plateforme et opérationnels
3. **Révision régulière** : Auditer périodiquement les permissions
4. **Documentation** : Documenter les permissions et leurs usages

## 🚀 Déploiement

### 1. Initialisation des Permissions

```python
# Exécuter le script d'initialisation
python manage.py setup_platform_roles
```

### 2. Migration des Données

```python
# Créer les permissions de base
from platformmgmt.permissions_data import create_permissions
create_permissions()

# Créer les rôles de plateforme
from platformmgmt.permissions_data import create_platform_roles
create_platform_roles()
```

### 3. Configuration des ViewSets

```python
# Mettre à jour les ViewSets existants
from core.permission_config import apply_permissions_to_viewset

# Appliquer automatiquement les permissions
PeseeViewSet = apply_permissions_to_viewset(PeseeViewSet)
```

## 📝 Exemples Pratiques

### Exemple 1: ViewSet avec Permissions Granulaires

```python
class PeseeViewSet(TenantScopedMixin, viewsets.ModelViewSet):
    queryset = Pesee.objects.all()
    serializer_class = PeseeSerializer
    
    def get_permissions(self):
        if self.action == 'list':
            return [IsAuthenticated(), HasPermission('weighing.read')()]
        elif self.action == 'create':
            return [IsAuthenticated(), HasPermission('weighing.create')()]
        elif self.action == 'cancel':
            return [IsAuthenticated(), HasPermission('weighing.cancel')()]
        else:
            return [IsAuthenticated()]
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        # Vérifier les permissions
        if not HasPermission('weighing.cancel').check_permission(request, self):
            return Response(
                {"error": "Permission refusée"}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Logique d'annulation
        pesee = self.get_object()
        pesee.statut = StatutPesee.ANNULEE
        pesee.save()
        
        return Response({"message": "Pesée annulée"})
```

### Exemple 2: Permissions Conditionnelles

```python
class ProductViewSet(viewsets.ModelViewSet):
    queryset = Produit.objects.all()
    serializer_class = ProduitSerializer
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            # Lecture pour tous les utilisateurs authentifiés
            return [IsAuthenticated()]
        elif self.action == 'create':
            # Création pour les administrateurs et gestionnaires
            return [IsAuthenticated(), IsSiteAdmin()]
        else:
            # Modification/suppression pour les administrateurs seulement
            return [IsAuthenticated(), IsSiteAdmin()]
```

### Exemple 3: Permissions Multi-Niveaux

```python
class UserManagementViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            # Lecture pour les administrateurs et gestionnaires
            return [IsAuthenticated(), IsTenantAdmin()]
        elif self.action == 'create':
            # Création pour les propriétaires et administrateurs
            return [IsAuthenticated(), IsTenantOwner()]
        else:
            # Modification/suppression pour les propriétaires seulement
            return [IsAuthenticated(), IsTenantOwner()]
```

## 🆘 Dépannage

### Problèmes Courants

1. **Permission refusée**
   - Vérifier que l'utilisateur a le bon rôle
   - Vérifier que le rôle a la permission requise
   - Vérifier que l'assignation est active

2. **Isolation tenant**
   - Vérifier que les headers `X-Tenant-ID` et `X-Site-ID` sont présents
   - Vérifier que l'utilisateur est assigné au bon tenant/site

3. **Performance**
   - Utiliser `select_related` et `prefetch_related` pour optimiser les requêtes
   - Mettre en cache les permissions fréquemment utilisées

### Commandes de Diagnostic

```python
# Vérifier les permissions d'un utilisateur
from core.permissions import get_user_permissions
permissions = get_user_permissions(user, tenant_id, site_id)

# Vérifier les rôles d'un utilisateur
from core.permissions import get_user_roles
roles = get_user_roles(user, tenant_id, site_id)

# Vérifier une permission spécifique
from core.permissions import has_permission
result = has_permission(user, 'weighing.read', tenant_id, site_id)
```

## 📚 Ressources

- [Documentation Django REST Framework - Permissions](https://www.django-rest-framework.org/api-guide/permissions/)
- [Documentation Django - Groups and Permissions](https://docs.djangoproject.com/en/stable/topics/auth/default/#groups)
- [Guide de sécurité Django](https://docs.djangoproject.com/en/stable/topics/security/)
