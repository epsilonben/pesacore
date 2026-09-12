# 🏗️ Architecture des Rôles et Permissions

## 📋 Vue d'ensemble

Le système de permissions utilise **4 niveaux hiérarchiques** de rôles :

```
PLATFORM (Global) → TENANT (Par tenant) → SITE (Par site) → OPERATIONNEL (Par site spécifique)
```

## 🔧 1. RÔLES DE PLATEFORME (Groupes Django)

**Accès GLOBAL** - Pas d'assignation de site/tenant nécessaire

| Rôle | Description | Permissions |
|------|-------------|-------------|
| `PLATFORM_SUPER_ADMIN` | Administrateur suprême | Accès complet à toute la plateforme |
| `PLATFORM_ADMIN` | Administrateur de plateforme | Gestion des tenants et sites |
| `PLATFORM_SUPPORT` | Support technique | Accès limité pour le support |

**Stockage :** `django.contrib.auth.models.Group`
**Exemple :** `platform_platform_super_admin`

## 🏢 2. RÔLES DE TENANT (UserRole)

**Gestion par TENANT** - Assignés à un tenant, peuvent gérer plusieurs sites

| Rôle | Description | Scope |
|------|-------------|-------|
| `TENANT_OWNER` | Propriétaire du tenant | Tous droits sur le tenant |
| `TENANT_ADMIN` | Administrateur du tenant | Gestion des sites du tenant |
| `TENANT_MANAGER` | Gestionnaire du tenant | Droits limités sur le tenant |

**Stockage :** `weighing.models.UserRole`
**Assignation :** Via `UserRole` avec référence au tenant

## 🏭 3. RÔLES DE SITE (UserRole)

**Gestion par SITE** - Assignés à un tenant, peuvent gérer plusieurs sites

| Rôle | Description | Scope |
|------|-------------|-------|
| `SITE_ADMIN` | Administrateur du site | Tous droits sur le site |
| `SITE_MANAGER` | Gestionnaire du site | Supervision du site |
| `SITE_SUPERVISOR` | Superviseur du site | Supervision des opérations |

**Stockage :** `weighing.models.UserRole`
**Assignation :** Via `UserRole` avec référence au site

## ⚙️ 4. RÔLES OPÉRATIONNELS (UserSite)

**Assignés à un SITE spécifique** - Un seul site par assignation

| Rôle | Description | Scope |
|------|-------------|-------|
| `ADMIN` | Administrateur opérationnel | Tous droits sur le site assigné |
| `MANAGER` | Gestionnaire opérationnel | Droits étendus sur le site |
| `OPERATOR` | Opérateur de base | Droits de base pour les pesées |
| `QUALITY_AGENT` | Agent qualité | Analyse et refoulement |
| `STORE_MANAGER` | Gestionnaire de stock | Gestion complète du stock |
| `VIEWER` | Consultation simple | Lecture seule (peut être sur plusieurs sites) |

**Stockage :** `sitesmgmt.models.UserSite`
**Assignation :** Via `UserSite` avec `role_on_site` et `site_id`

## 🔄 Flux de récupération des permissions

```python
def get_user_permissions(user, tenant_id=None, site_id=None):
    permissions = []
    
    # 1. Rôles personnalisés (UserRole) - TENANT/SITE/OPERATIONNEL
    user_roles = UserRole.objects.filter(user=user, is_active=True)
    for user_role in user_roles:
        role_permissions = RolePermission.objects.filter(role=user_role.role)
        permissions.extend(role_permissions)
    
    # 2. Groupes Django (PLATFORM)
    for group in user.groups.all():
        if group.name.startswith('platform_'):
            role_name = group.name.replace('platform_platform_', 'PLATFORM_')
            platform_permissions = get_platform_permissions(role_name)
            permissions.extend(platform_permissions)
    
    # 3. Rôles opérationnels (UserSite) - SITE spécifique
    assignments = UserSite.objects.filter(user=user, is_active=True)
    for assignment in assignments:
        site_permissions = get_site_permissions(assignment.role_on_site)
        permissions.extend(site_permissions)
    
    return permissions
```

## 📊 Exemple concret : epsilonben

```python
# Configuration actuelle
user = User.objects.get(username='epsilonben')

# 1. Groupe Django (PLATFORM)
groups = ['platform_platform_super_admin']
# → PLATFORM_SUPER_ADMIN (18 permissions globales)

# 2. Rôle personnalisé (OPERATIONNEL)
user_roles = ['ADMIN']
# → ADMIN (13 permissions métier)

# Résultat : 31 permissions totales
```

## 🎯 Hiérarchie des permissions

```
PLATFORM_SUPER_ADMIN (31 permissions)
    ↓
PLATFORM_ADMIN (25 permissions)
    ↓
PLATFORM_SUPPORT (15 permissions)
    ↓
TENANT_OWNER (20 permissions)
    ↓
TENANT_ADMIN (15 permissions)
    ↓
TENANT_MANAGER (10 permissions)
    ↓
SITE_ADMIN (18 permissions)
    ↓
SITE_MANAGER (12 permissions)
    ↓
SITE_SUPERVISOR (8 permissions)
    ↓
ADMIN (13 permissions)
    ↓
MANAGER (10 permissions)
    ↓
OPERATOR (6 permissions)
    ↓
QUALITY_AGENT (7 permissions)
    ↓
STORE_MANAGER (5 permissions)
    ↓
VIEWER (4 permissions)
```

## 🔧 Configuration recommandée

### Pour un Super Administrateur :
- ✅ Groupe : `platform_platform_super_admin`
- ✅ Rôle : `ADMIN` (optionnel, pour compatibilité)
- ❌ Pas d'assignation UserSite nécessaire

### Pour un Administrateur de Site :
- ❌ Pas de groupe platform
- ✅ Rôle : `SITE_ADMIN` via UserRole
- ✅ Assignation : `UserSite` avec `role_on_site='ADMIN'`

### Pour un Opérateur :
- ❌ Pas de groupe platform
- ❌ Pas de rôle UserRole
- ✅ Assignation : `UserSite` avec `role_on_site='OPERATOR'`

## 🚀 Avantages de cette architecture

1. **Flexibilité** : 4 niveaux de granularité
2. **Multi-tenant** : Isolation entre tenants
3. **Multi-site** : Gestion par site
4. **Évolutivité** : Ajout facile de nouveaux rôles
5. **Sécurité** : Principe du moindre privilège
6. **Compatibilité** : Intégration avec Django Groups
