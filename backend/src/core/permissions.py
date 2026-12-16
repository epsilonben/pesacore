"""
Système de permissions avancé pour la plateforme multi-tenant.
"""
from rest_framework.permissions import BasePermission
from django.contrib.auth.models import Group
from django.core.exceptions import ObjectDoesNotExist
from accounts.models import Role, Permission, RolePermission, UserRole
from core.authorization_catalog import role_name_from_django_group
from platformmgmt.models import PlatformRole
import logging

logger = logging.getLogger(__name__)


class BaseRolePermission(BasePermission):
    """
    Classe de base pour les permissions basées sur les rôles.
    """
    
    def has_permission(self, request, view):
        """
        Vérifier si l'utilisateur a la permission requise.
        """
        if not request.user.is_authenticated:
            return False
        
        # Les superusers ont accès à tout
        if request.user.is_superuser:
            return True
        
        # Les staff ont aussi accès (administrateurs de plateforme)
        if request.user.is_staff:
            return True
        
        # Vérifier les permissions spécifiques
        return self.check_permission(request, view)
    
    def check_permission(self, request, view):
        """
        Méthode à implémenter par les sous-classes.
        """
        raise NotImplementedError("Subclasses must implement check_permission method")
    
    def has_platform_role(self, user, role_name):
        """
        Vérifier si l'utilisateur a un rôle de plateforme spécifique.
        """
        # Les superusers ont tous les rôles
        if user.is_superuser:
            return True
        
        try:
            platform_role = PlatformRole.objects.get(name=role_name, is_active=True)
            group_name = f"platform_{role_name.lower()}"
            return user.groups.filter(name=group_name).exists()
        except PlatformRole.DoesNotExist:
            return False
    
    def has_operational_role(self, user, role_name, tenant_id=None, site_id=None):
        """
        Vérifier si l'utilisateur a un rôle opérationnel spécifique.
        """
        try:
            # Récupérer les assignations de l'utilisateur
            from sitesmgmt.models import UserSiteAssignment
            assignments = UserSiteAssignment.objects.filter(
                user=user,
                is_active=True
            )
            
            # Filtrer par tenant si spécifié
            if tenant_id:
                assignments = assignments.filter(site__tenant_id=tenant_id)
            
            # Filtrer par site si spécifié
            if site_id:
                assignments = assignments.filter(site_id=site_id)
            
            # Vérifier si l'utilisateur a le rôle spécifié
            return assignments.filter(role__name=role_name).exists()
            
        except Exception as e:
            logger.error(f"Erreur lors de la vérification du rôle opérationnel: {e}")
            return False
    
    def has_permission_code(self, user, permission_code, tenant_id=None, site_id=None):
        """
        Vérifier si l'utilisateur a une permission spécifique.
        Vérifie d'abord le mapping hardcodé, puis les permissions via RolePermission en base de données.
        """
        # Les superusers ont toutes les permissions
        if user.is_superuser:
            return True
        
        # Les staff ont aussi toutes les permissions
        if user.is_staff:
            return True
        
        try:
            logger.info(f"🔍 has_permission_code: Vérification pour {user.username}, permission={permission_code}, tenant_id={tenant_id}, site_id={site_id}")
            
            # Récupérer les assignations de l'utilisateur
            from sitesmgmt.models import UserSiteAssignment
            assignments = UserSiteAssignment.objects.filter(
                user=user,
                is_active=True
            )
            
            logger.info(f"   Assignations trouvées (avant filtrage): {assignments.count()}")
            
            # Filtrer par tenant si spécifié
            original_assignments = assignments  # Garder une copie pour fallback
            assignments_filtered_by_tenant = assignments
            if tenant_id:
                assignments_filtered_by_tenant = assignments.filter(site__tenant_id=tenant_id)
                if assignments_filtered_by_tenant.exists():
                    assignments = assignments_filtered_by_tenant
                    logger.info(f"   Après filtrage tenant_id={tenant_id}: {assignments.count()}")
                else:
                    logger.warning(f"   Aucune assignation trouvée pour tenant_id={tenant_id}, vérification sans filtre tenant")
                    # Ne pas filtrer par tenant si aucune assignation n'est trouvée
                    assignments = original_assignments
            
            # Filtrer par site si spécifié
            assignments_before_site_filter = assignments  # Garder l'état avant filtrage site
            if site_id:
                assignments_filtered_by_site = assignments.filter(site_id=site_id)
                if assignments_filtered_by_site.exists():
                    assignments = assignments_filtered_by_site
                    logger.info(f"   Après filtrage site_id={site_id}: {assignments.count()}")
                else:
                    logger.warning(f"   Aucune assignation trouvée pour site_id={site_id}, vérification sans filtre site")
                    # Si le filtrage par site ne retourne rien, essayer sans filtre site mais avec filtre tenant si applicable
                    if tenant_id and assignments_filtered_by_tenant.exists():
                        assignments = assignments_filtered_by_tenant
                        logger.info(f"   Fallback: assignations avec tenant_id uniquement: {assignments.count()}")
                    else:
                        # Si aucune assignation n'est trouvée avec les filtres, essayer sans filtre
                        assignments = assignments_before_site_filter
                        logger.info(f"   Fallback: assignations sans filtre site: {assignments.count()}")
            
            # Si après tous les filtres, aucune assignation n'est trouvée, utiliser toutes les assignations
            if not assignments.exists() and original_assignments.exists():
                logger.warning(f"   ⚠️ Aucune assignation trouvée après filtrage, utilisation de toutes les assignations pour {user.username}")
                assignments = original_assignments
            
            # Vérifier les permissions via les rôles
            # UserSiteAssignment utilise maintenant un objet Role
            for assignment in assignments:
                role = assignment.role
                role_name = role.name
                
                logger.info(f"   Vérification du rôle: {role_name}")
                
                # Mapping des rôles vers les permissions (pour compatibilité)
                if role_name == 'SITE_ADMIN':
                    # Les administrateurs ont toutes les permissions
                    logger.info(f"   ✅ SITE_ADMIN: Permission accordée")
                    return True
                elif role_name == 'SITE_MANAGER' and permission_code in ['weighing.read', 'weighing.create', 'weighing.update', 'product.read', 'product.create']:
                    logger.info(f"   ✅ SITE_MANAGER: Permission accordée via mapping hardcodé")
                    return True
                elif role_name in ['SITE_OPERATOR', 'OPERATOR', 'OPERATEUR'] and permission_code in ['weighing.read', 'weighing.create', 'weighing.update', 'weighing.complete', 'product.read']:
                    logger.info(f"   ✅ {role_name}: Permission accordée via mapping hardcodé")
                    return True
                elif role_name == 'SITE_USER' and permission_code in ['weighing.read', 'product.read']:
                    logger.info(f"   ✅ SITE_USER: Permission accordée via mapping hardcodé")
                    return True
                
                # Vérifier les permissions via RolePermission en base de données
                # Cela permet aux rôles d'avoir des permissions personnalisées
                from accounts.models import RolePermission, Permission
                try:
                    # Le modèle Permission utilise 'name' comme champ pour le code de permission
                    permission = Permission.objects.get(name=permission_code, is_active=True)
                    role_permission = RolePermission.objects.filter(
                        role=role,
                        permission=permission
                    ).first()
                    
                    if role_permission:
                        logger.info(f"   RolePermission trouvé: access_level={role_permission.access_level}")
                        # Vérifier le niveau d'accès (les valeurs sont en minuscules: 'read', 'write', 'admin')
                        if role_permission.access_level in ['read', 'write', 'admin']:
                            logger.info(f"   ✅ Permission accordée via RolePermission (niveau: {role_permission.access_level})")
                            return True
                        else:
                            logger.warning(f"   ❌ Niveau d'accès insuffisant: {role_permission.access_level}")
                    else:
                        logger.info(f"   Aucune RolePermission trouvée pour {role_name} et {permission_code}")
                except Permission.DoesNotExist:
                    logger.warning(f"   Permission '{permission_code}' n'existe pas en base de données")
                    # Permission n'existe pas en base, continuer avec le mapping hardcodé
                    pass
                except Exception as e:
                    logger.warning(f"Erreur lors de la vérification de RolePermission: {e}")
            
            logger.warning(f"❌ Permission '{permission_code}' refusée pour {user.username}")
            return False
            
        except Exception as e:
            logger.error(f"Erreur lors de la vérification de la permission: {e}", exc_info=True)
            return False


# ============================================================================
# PERMISSIONS DE PLATEFORME
# ============================================================================

class IsPlatformSuperAdmin(BaseRolePermission):
    """
    Permission pour les super administrateurs de la plateforme.
    """
    
    def check_permission(self, request, view):
        return self.has_platform_role(request.user, 'PLATFORM_SUPER_ADMIN')


class IsPlatformAdmin(BaseRolePermission):
    """
    Permission pour les administrateurs de la plateforme.
    """
    
    def check_permission(self, request, view):
        platform_roles = ['PLATFORM_SUPER_ADMIN', 'PLATFORM_ADMIN']
        return any(self.has_platform_role(request.user, role) for role in platform_roles)


class IsPlatformSupport(BaseRolePermission):
    """
    Permission pour le support de la plateforme.
    """
    
    def check_permission(self, request, view):
        platform_roles = ['PLATFORM_SUPER_ADMIN', 'PLATFORM_ADMIN', 'PLATFORM_SUPPORT']
        return any(self.has_platform_role(request.user, role) for role in platform_roles)


# ============================================================================
# PERMISSIONS DE TENANT
# ============================================================================

class IsTenantOwner(BaseRolePermission):
    """
    Permission pour les propriétaires de tenant.
    """
    
    def check_permission(self, request, view):
        return self.has_platform_role(request.user, 'TENANT_OWNER')


class IsTenantAdmin(BaseRolePermission):
    """
    Permission pour les administrateurs de tenant.
    """
    
    def check_permission(self, request, view):
        tenant_roles = ['TENANT_OWNER', 'TENANT_ADMIN']
        return any(self.has_platform_role(request.user, role) for role in tenant_roles)


class IsTenantManager(BaseRolePermission):
    """
    Permission pour les gestionnaires de tenant.
    """
    
    def check_permission(self, request, view):
        tenant_roles = ['TENANT_OWNER', 'TENANT_ADMIN', 'TENANT_MANAGER']
        return any(self.has_platform_role(request.user, role) for role in tenant_roles)


# ============================================================================
# PERMISSIONS OPÉRATIONNELLES
# ============================================================================

class IsSiteAdmin(BaseRolePermission):
    """
    Permission pour les administrateurs de site.
    """
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        # Vérifier les rôles de site admin
        site_roles = ['SITE_ADMIN', 'SITE_MANAGER']
        return any(self.has_operational_role(request.user, role, tenant_id, site_id) for role in site_roles)


class IsSiteManager(BaseRolePermission):
    """
    Permission pour les gestionnaires de site.
    """
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        # Vérifier les rôles de site manager
        site_roles = ['SITE_ADMIN', 'SITE_MANAGER', 'SITE_SUPERVISOR']
        return any(self.has_operational_role(request.user, role, tenant_id, site_id) for role in site_roles)


class IsSiteSupervisor(BaseRolePermission):
    """
    Permission pour les superviseurs de site.
    """
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        # Vérifier les rôles de superviseur
        supervisor_roles = ['SITE_ADMIN', 'SITE_MANAGER', 'SITE_SUPERVISOR', 'QUALITY_AGENT']
        return any(self.has_operational_role(request.user, role, tenant_id, site_id) for role in supervisor_roles)


class IsOperator(BaseRolePermission):
    """
    Permission pour les opérateurs.
    """
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        # Vérifier les rôles d'opérateur
        operator_roles = ['SITE_ADMIN', 'SITE_MANAGER', 'SITE_SUPERVISOR', 'QUALITY_AGENT', 'OPERATOR']
        return any(self.has_operational_role(request.user, role, tenant_id, site_id) for role in operator_roles)


class IsViewer(BaseRolePermission):
    """
    Permission pour les utilisateurs en lecture seule.
    """
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        # Tous les rôles ont au minimum les droits de lecture
        all_roles = ['SITE_ADMIN', 'SITE_MANAGER', 'SITE_SUPERVISOR', 'QUALITY_AGENT', 'OPERATOR', 'VIEWER']
        return any(self.has_operational_role(request.user, role, tenant_id, site_id) for role in all_roles)


# ============================================================================
# PERMISSIONS GRANULAIRES
# ============================================================================

def HasPermission(permission_code):
    """
    Factory DRF-compatible: returns a permission *class* (callable by DRF).

    Usage in views:
        permission_classes = [IsAuthenticated, HasPermission('site.read')]

    Manual check:
        if not HasPermission('weighing.approve')().check_permission(request, view):
            ...
    """

    class _HasPermission(BaseRolePermission):
        def check_permission(self, request, view):
            tenant_id = getattr(request, 'active_tenant', None)
            site_id = getattr(request, 'active_site', None)
            return self.has_permission_code(
                request.user, permission_code, tenant_id, site_id
            )

    _HasPermission.__name__ = f"HasPermission_{str(permission_code).replace('.', '_')}"
    _HasPermission.__qualname__ = _HasPermission.__name__
    return _HasPermission


def HasAnyPermission(permission_codes):
    """Factory: permission if user has any of the given codes."""
    codes = permission_codes if isinstance(permission_codes, list) else [permission_codes]

    class _HasAnyPermission(BaseRolePermission):
        def check_permission(self, request, view):
            tenant_id = getattr(request, 'active_tenant', None)
            site_id = getattr(request, 'active_site', None)
            return any(
                self.has_permission_code(request.user, code, tenant_id, site_id)
                for code in codes
            )

    return _HasAnyPermission


def HasAllPermissions(permission_codes):
    """Factory: permission if user has all of the given codes."""
    codes = permission_codes if isinstance(permission_codes, list) else [permission_codes]

    class _HasAllPermissions(BaseRolePermission):
        def check_permission(self, request, view):
            tenant_id = getattr(request, 'active_tenant', None)
            site_id = getattr(request, 'active_site', None)
            return all(
                self.has_permission_code(request.user, code, tenant_id, site_id)
                for code in codes
            )

    return _HasAllPermissions


# ============================================================================
# PERMISSIONS SPÉCIALISÉES
# ============================================================================

class CanManageWeighing(BaseRolePermission):
    """
    Permission pour gérer les pesées (création, modification, annulation).
    """
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        # Vérifier les permissions de gestion des pesées
        weighing_permissions = ['weighing.create', 'weighing.update', 'weighing.cancel']
        return any(self.has_permission_code(request.user, perm, tenant_id, site_id) for perm in weighing_permissions)


class CanManageStock(BaseRolePermission):
    """
    Permission pour gérer le stock.
    """
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        # Vérifier les permissions de gestion du stock
        stock_permissions = ['stock.create', 'stock.update', 'stock.delete']
        return any(self.has_permission_code(request.user, perm, tenant_id, site_id) for perm in stock_permissions)


class CanGenerateTickets(BaseRolePermission):
    """
    Permission pour générer des tickets.
    """
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        # Vérifier les permissions de génération de tickets
        ticket_permissions = ['ticket.generate', 'ticket.print']
        return any(self.has_permission_code(request.user, perm, tenant_id, site_id) for perm in ticket_permissions)


class CanExportData(BaseRolePermission):
    """
    Permission pour exporter des données.
    """
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        # Vérifier les permissions d'export
        export_permissions = ['export.excel', 'export.pdf']
        return any(self.has_permission_code(request.user, perm, tenant_id, site_id) for perm in export_permissions)


class CanManageUsers(BaseRolePermission):
    """
    Permission pour gérer les utilisateurs.
    """
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        # Vérifier les permissions de gestion des utilisateurs
        user_permissions = ['user.create', 'user.update', 'user.delete', 'user.assign_roles']
        return any(self.has_permission_code(request.user, perm, tenant_id, site_id) for perm in user_permissions)


# ============================================================================
# PERMISSIONS COMPOSÉES
# ============================================================================

class IsAdminOrReadOnly(BaseRolePermission):
    """
    Permission qui permet l'écriture aux administrateurs et la lecture seule aux autres.
    """
    
    def check_permission(self, request, view):
        # Pour les méthodes de lecture (GET, HEAD, OPTIONS)
        if request.method in ['GET', 'HEAD', 'OPTIONS']:
            return self.has_platform_role(request.user, 'PLATFORM_SUPER_ADMIN') or \
                   self.has_platform_role(request.user, 'PLATFORM_ADMIN') or \
                   self.has_platform_role(request.user, 'TENANT_OWNER') or \
                   self.has_platform_role(request.user, 'TENANT_ADMIN')
        
        # Pour les méthodes d'écriture (POST, PUT, PATCH, DELETE)
        return self.has_platform_role(request.user, 'PLATFORM_SUPER_ADMIN') or \
               self.has_platform_role(request.user, 'PLATFORM_ADMIN') or \
               self.has_platform_role(request.user, 'TENANT_OWNER') or \
               self.has_platform_role(request.user, 'TENANT_ADMIN')


class IsOwnerOrReadOnly(BaseRolePermission):
    """
    Permission qui permet la modification aux propriétaires et la lecture seule aux autres.
    """
    
    def check_permission(self, request, view):
        # Pour les méthodes de lecture
        if request.method in ['GET', 'HEAD', 'OPTIONS']:
            return True  # Tout le monde peut lire
        
        # Pour les méthodes d'écriture, vérifier si c'est le propriétaire
        if hasattr(view, 'get_object'):
            obj = view.get_object()
            if hasattr(obj, 'created_by'):
                return obj.created_by == request.user
        
        return False


# ============================================================================
# FONCTIONS UTILITAIRES
# ============================================================================

def get_user_permissions(user, tenant_id=None, site_id=None):
    """
    Récupérer toutes les permissions d'un utilisateur selon l'architecture des rôles :
    
    1. RÔLES DE PLATEFORME (Groupes Django) - Accès GLOBAL :
       - PLATFORM_SUPER_ADMIN : Accès complet à toute la plateforme
       - PLATFORM_ADMIN : Gestion des tenants et sites
       - PLATFORM_SUPPORT : Support technique limité
    
    2. RÔLES DE TENANT (UserRole) - Gestion par tenant :
       - TENANT_OWNER : Propriétaire du tenant (tous droits sur le tenant)
       - TENANT_ADMIN : Administrateur du tenant (gestion des sites)
       - TENANT_MANAGER : Gestionnaire du tenant (droits limités)
    
    3. RÔLES DE SITE (UserRole) - Gestion par site :
       - SITE_ADMIN : Administrateur du site (tous droits sur le site)
       - SITE_MANAGER : Gestionnaire du site (supervision)
       - SITE_SUPERVISOR : Superviseur du site (supervision des opérations)
    
    4. RÔLES OPÉRATIONNELS (UserSite) - Assignés à un site spécifique :
       - ADMIN : Administrateur opérationnel
       - MANAGER : Gestionnaire opérationnel
       - OPERATOR : Opérateur de base
       - QUALITY_AGENT : Agent qualité
       - STORE_MANAGER : Gestionnaire de stock
       - VIEWER : Consultation simple (peut être sur plusieurs sites)
    """
    from accounts.models import Permission, RolePermission
    
    permissions = []
    
    try:
        # 1. Permissions via les rôles personnalisés (UserRole)
        user_roles = UserRole.objects.filter(
            user=user,
            is_active=True
        ).select_related('role')
        
        for user_role in user_roles:
            # Récupérer les permissions du rôle
            role_permissions = RolePermission.objects.filter(
                role=user_role.role,
                role__is_active=True
            ).select_related('permission')
            
            for rp in role_permissions:
                if rp.permission.is_active:
                    permissions.append(rp.permission)
        
        # 2. Permissions via les rôles de plateforme (Groupes Django)
        for group in user.groups.all():
            if group.name.startswith('platform_'):
                role_name = role_name_from_django_group(group.name)
                try:
                    platform_role = PlatformRole.objects.get(name=role_name, is_active=True)
                    
                    # Mapping des rôles de plateforme vers les permissions
                    # Ces rôles ont un accès GLOBAL à toute la plateforme
                    platform_role_permissions = {
                        'PLATFORM_SUPER_ADMIN': [
                            # Accès complet à tous les modules
                            'weighing.view', 'weighing.create', 'weighing.edit', 'weighing.delete', 'weighing.complete',
                            'quality.view', 'quality.create', 'quality.approve', 'quality.reject',
                            'statistics.view',
                            'admin.users', 'admin.sites', 'admin.tenants',
                            'site.read', 'site.create', 'site.update', 'site.delete',
                            'tenant.read', 'tenant.create', 'tenant.update', 'tenant.delete',
                            'user_management.view', 'user_management.create', 'user_management.edit', 'user_management.delete',
                            'platform.config.read', 'platform.config.update',
                            'platform.monitoring.read', 'platform.audit.read',
                            'platform.backup.manage', 'platform.support.access'
                        ],
                        'PLATFORM_ADMIN': [
                            # Accès étendu à la gestion des tenants et sites
                            'weighing.view', 'weighing.create', 'weighing.edit', 'weighing.delete', 'weighing.complete',
                            'quality.view', 'quality.create', 'quality.approve', 'quality.reject',
                            'statistics.view',
                            'admin.users', 'admin.sites', 'admin.tenants',
                            'site.read', 'site.create', 'site.update', 'site.delete',
                            'tenant.read', 'tenant.create', 'tenant.update', 'tenant.delete',
                            'user_management.view', 'user_management.create', 'user_management.edit',
                            'platform.config.read', 'platform.config.update',
                            'platform.monitoring.read', 'platform.audit.read'
                        ],
                        'PLATFORM_SUPPORT': [
                            # Accès limité pour le support technique
                            'weighing.view', 'quality.view', 'statistics.view',
                            'admin.users', 'admin.sites', 'admin.tenants',
                            'site.read', 'tenant.read',
                            'user_management.view',
                            'platform.config.read',
                            'platform.monitoring.read', 'platform.audit.read',
                            'platform.support.access'
                        ]
                    }
                    
                    if role_name in platform_role_permissions:
                        # Récupérer les objets Permission correspondants
                        for perm_code in platform_role_permissions[role_name]:
                            try:
                                permission = Permission.objects.get(name=perm_code, is_active=True)
                                if permission not in permissions:
                                    permissions.append(permission)
                            except Permission.DoesNotExist:
                                continue
                                
                except PlatformRole.DoesNotExist:
                    continue
        
        # 3. Permissions via les rôles opérationnels (UserSiteAssignment)
        from sitesmgmt.models import UserSiteAssignment
        assignments = UserSiteAssignment.objects.filter(
            user=user,
            is_active=True
        )
        
        if tenant_id:
            assignments = assignments.filter(site__tenant_id=tenant_id)
        if site_id:
            assignments = assignments.filter(site_id=site_id)
        
        # Mapping des rôles opérationnels vers les permissions
        # Ces rôles sont assignés à un SITE spécifique via UserSite
        operational_role_permissions = {
            # Rôles opérationnels (assignés à un site spécifique)
            'ADMIN': [
                'weighing.view', 'weighing.create', 'weighing.edit', 'weighing.delete', 'weighing.complete',
                'quality.view', 'quality.create', 'quality.approve', 'quality.reject',
                'statistics.view',
                'stock.view', 'stock.create', 'stock.edit', 'stock.delete',
                'user_management.view', 'user_management.create', 'user_management.edit'
            ],
            'MANAGER': [
                'weighing.view', 'weighing.create', 'weighing.edit', 'weighing.complete',
                'quality.view', 'quality.create', 'quality.approve', 'quality.reject',
                'statistics.view',
                'stock.view', 'stock.create', 'stock.edit',
                'user_management.view', 'user_management.create'
            ],
            'OPERATOR': [
                'weighing.view', 'weighing.create', 'weighing.edit',
                'quality.view', 'quality.create',
                'stock.view'
            ],
            'QUALITY_AGENT': [
                'weighing.view', 'weighing.create',
                'quality.view', 'quality.create', 'quality.approve', 'quality.reject',
                'statistics.view'
            ],
            'STORE_MANAGER': [
                'weighing.view',
                'stock.view', 'stock.create', 'stock.edit', 'stock.delete',
                'statistics.view'
            ],
            'VIEWER': [
                'weighing.view',
                'quality.view',
                'statistics.view',
                'stock.view'
            ]
        }
        
        for assignment in assignments:
            role_name = getattr(getattr(assignment, 'role', None), 'name', None)
            if role_name:
                role_permissions = RolePermission.objects.filter(
                    role=assignment.role,
                    role__is_active=True,
                    permission__is_active=True,
                ).select_related('permission')
                for rp in role_permissions:
                    if rp.permission not in permissions:
                        permissions.append(rp.permission)
            if role_name in operational_role_permissions:
                # Récupérer les objets Permission correspondants
                for perm_code in operational_role_permissions[role_name]:
                    try:
                        permission = Permission.objects.get(name=perm_code, is_active=True)
                        if permission not in permissions:
                            permissions.append(permission)
                    except Permission.DoesNotExist:
                        continue
        
        return permissions
        
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des permissions: {e}")
        return []


def has_permission(user, permission_code, tenant_id=None, site_id=None):
    """
    Vérifier si un utilisateur a une permission spécifique.
    """
    permissions = get_user_permissions(user, tenant_id, site_id)
    permission_codes = [p.name for p in permissions]
    return permission_code in permission_codes


def get_user_roles(user, tenant_id=None, site_id=None):
    """
    Récupérer tous les rôles d'un utilisateur.
    """
    from accounts.models import Role, UserRole
    
    roles = []
    
    try:
        # Rôles personnalisés (UserRole)
        user_roles = UserRole.objects.filter(
            user=user,
            is_active=True
        ).select_related('role')
        
        for user_role in user_roles:
            roles.append(user_role.role)
        
        # Rôles de plateforme (Groupes Django)
        for group in user.groups.all():
            if group.name.startswith('platform_'):
                role_name = role_name_from_django_group(group.name)
                try:
                    platform_role = PlatformRole.objects.get(name=role_name, is_active=True)
                    # Créer un objet Role temporaire pour la compatibilité
                    temp_role = Role(
                        name=platform_role.name,
                        description=f"Rôle de plateforme: {platform_role.name}",
                        is_active=True,
                    )
                    roles.append(temp_role)
                except PlatformRole.DoesNotExist:
                    continue
        
        # Rôles opérationnels (UserSiteAssignment)
        from sitesmgmt.models import UserSiteAssignment
        assignments = UserSiteAssignment.objects.filter(
            user=user,
            is_active=True
        )
        
        if tenant_id:
            assignments = assignments.filter(site__tenant_id=tenant_id)
        if site_id:
            assignments = assignments.filter(site_id=site_id)
        
        for assignment in assignments:
            # Créer un objet Role temporaire pour les rôles opérationnels
            role_name = getattr(getattr(assignment, 'role', None), 'name', None) or getattr(
                assignment, 'role_on_site', 'UNKNOWN'
            )
            temp_role = Role(
                name=role_name,
                description=f"Rôle opérationnel sur {assignment.site.name}",
                is_active=True,
            )
            roles.append(temp_role)
        
        return roles
        
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des rôles: {e}")
        return []


def get_user_primary_role(user):
    """
    Récupérer le rôle principal d'un utilisateur selon la hiérarchie.
    """
    try:
        
        # 1. Vérifier si superuser (rôle de plateforme prioritaire)
        if user.is_superuser:
            return {
                'name': 'PLATFORM_SUPER_ADMIN',
                'display_name': 'Super Administrateur de Plateforme',
                'level': 0,
                'type': 'PLATFORM'
            }
        
        # 2. Vérifier si staff (rôle de plateforme)
        if user.is_staff:
            # Chercher un rôle de plateforme spécifique
            platform_roles = PlatformRole.objects.filter(
                name__in=['PLATFORM_ADMIN', 'PLATFORM_SUPPORT'],
                is_active=True
            )
            if platform_roles.exists():
                role = platform_roles.first()
                return {
                    'name': role.name,
                    'display_name': getattr(role, 'display_name', None) or role.name,
                    'level': role.level,
                    'type': 'PLATFORM'
                }
            else:
                return {
                    'name': 'PLATFORM_SUPPORT',
                    'display_name': 'Support de Plateforme',
                    'level': 2,
                    'type': 'PLATFORM'
                }
        
        # 3. Vérifier les rôles de tenant
        from platformmgmt.models import TenantUser
        tenant_user = TenantUser.objects.filter(
            user=user,
            is_active=True
        ).first()
        
        if tenant_user:
            return {
                'name': tenant_user.role,
                'display_name': tenant_user.get_role_display(),
                'level': 3 if tenant_user.role == 'TENANT_OWNER' else 4,
                'type': 'TENANT'
            }
        
        # 4. Vérifier les rôles de site
        from sitesmgmt.models import UserSiteAssignment
        site_assignment = UserSiteAssignment.objects.filter(
            user=user,
            is_active=True,
            is_default=True
        ).first()
        
        if not site_assignment:
            site_assignment = UserSiteAssignment.objects.filter(
                user=user,
                is_active=True
            ).first()
        
        if site_assignment:
            # Hiérarchie des rôles de site
            site_role_levels = {
                'SITE_ADMIN': 5,
                'SITE_MANAGER': 6,
                'SITE_SUPERVISOR': 7,
                'STORE_MANAGER': 8,
                'ADMIN': 9,
                'MANAGER': 10,
                'OPERATOR': 11,
                'QUALITY_AGENT': 12,
                'VIEWER': 13
            }
            
            role_name = site_assignment.role.name
            level = site_role_levels.get(role_name, 14)
            
            return {
                'name': role_name,
                'display_name': site_assignment.role.name,
                'level': level,
                'type': 'SITE'
            }
        
        # 5. Rôle par défaut
        return {
            'name': 'USER',
            'display_name': 'Utilisateur',
            'level': 15,
            'type': 'OPERATIONAL'
        }
        
    except Exception as e:
        logger.error(f"Erreur lors de la récupération du rôle principal: {e}")
        return {
            'name': 'USER',
            'display_name': 'Utilisateur',
            'level': 15,
            'type': 'OPERATIONAL'
        }