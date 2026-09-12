"""
Custom permissions for accounts app.
"""
import logging
from rest_framework import permissions
from django.contrib.auth.models import Group
from django.contrib.auth import get_user_model
from .models import Role, Permission, RolePermission

User = get_user_model()
logger = logging.getLogger(__name__)


class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Permission to check if user is owner or admin.
    """
    
    def has_object_permission(self, request, view, obj):
        """
        Check if user is owner or admin.
        """
        # Superusers can access everything
        if request.user.is_superuser:
            return True
            
        # Staff can access everything
        if request.user.is_staff:
            return True
            
        # Users can only access their own data
        return obj == request.user


class IsSiteUser(permissions.BasePermission):
    """
    Permission to check if user has access to a specific site.
    """
    
    def has_permission(self, request, view):
        """
        Check if user is authenticated.
        """
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        """
        Check if user has access to the object's site.
        """
        if not request.user.is_authenticated:
            return False
            
        # Superusers can access everything
        if request.user.is_superuser:
            return True
            
        # Staff can access everything
        if request.user.is_staff:
            return True
            
        # Check if object has a site attribute
        if hasattr(obj, 'default_site') and obj.default_site:
            from sitesmgmt.models import UserSiteAssignment
            return UserSiteAssignment.objects.filter(
                user=request.user,
                site=obj.default_site,
                is_active=True
            ).exists()
            
        return True


class CanManageUsers(permissions.BasePermission):
    """
    Permission to check if user can manage other users.
    """
    
    def has_permission(self, request, view):
        """
        Check if user can manage users.
        """
        if not request.user.is_authenticated:
            return False
            
        # Superusers can manage all users
        if request.user.is_superuser:
            return True
            
        # Staff can manage users from their sites
        if request.user.is_staff:
            return True
            
        return False
    
    def has_object_permission(self, request, view, obj):
        """
        Check if user can manage specific user.
        """
        if not request.user.is_authenticated:
            return False
            
        # Superusers can manage all users
        if request.user.is_superuser:
            return True
            
        # Staff can manage users from their sites
        if request.user.is_staff:
            if hasattr(obj, 'default_site') and obj.default_site:
                from sitesmgmt.models import UserSiteAssignment
                return UserSiteAssignment.objects.filter(
                    user=request.user,
                    site=obj.default_site,
                    is_active=True
                ).exists()
            return True
            
        return False


class HasRolePermission(permissions.BasePermission):
    """
    Permission to check if user has a specific role.
    """
    
    def __init__(self, required_role):
        self.required_role = required_role
        super().__init__()
    
    def has_permission(self, request, view):
        """
        Check if user has the required role.
        """
        if not request.user.is_authenticated:
            return False
        
        # Superusers can access everything
        if request.user.is_superuser:
            return True
        
        # Staff can access everything
        if request.user.is_staff:
            return True
        
        return request.user.has_role(self.required_role)


class IsOperateur(permissions.BasePermission):
    """
    Permission to check if user is an operator.
    """
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_operateur()


class IsAgentQualite(permissions.BasePermission):
    """
    Permission to check if user is a quality agent.
    """
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_agent_qualite()


class IsSuperviseur(permissions.BasePermission):
    """
    Permission to check if user is a supervisor.
    """
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_superviseur()


class IsAdministrateur(permissions.BasePermission):
    """
    Permission to check if user is an administrator.
    """
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_administrateur()


class CanManageQuality(permissions.BasePermission):
    """
    Permission to check if user can manage quality operations.
    """
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.can_manage_quality()


class CanManageUsersRole(permissions.BasePermission):
    """
    Permission to check if user can manage other users based on role.
    """
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.can_manage_users()


class HasSiteAccess(permissions.BasePermission):
    """
    Permission to check if user has access to a specific site.
    This permission integrates with the site assignment system.
    """
    
    def __init__(self, site_field='site'):
        self.site_field = site_field
        super().__init__()
    
    def has_permission(self, request, view):
        """
        Check if user is authenticated.
        """
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        """
        Check if user has access to the object's site.
        """
        if not request.user.is_authenticated:
            return False
        
        # Superusers can access everything
        if request.user.is_superuser:
            return True
        
        # Staff can access everything
        if request.user.is_staff:
            return True
        
        # Get the site from the object
        site = getattr(obj, self.site_field, None)
        if not site:
            return True  # If no site, allow access
        
        # Check user's access type
        user = request.user
        
        # Administrateurs ont un acces global
        if user.has_global_access():
            return True
        
        # Superviseurs ont un acces global par site
        if user.has_site_global_access():
            return True
        
        # Autres roles ont un acces limite aux sites assignes
        if user.has_site_limited_access():
            # Verifier si l'utilisateur a une assignation active pour ce site
            from sitesmgmt.models import UserSiteAssignment
            return UserSiteAssignment.objects.filter(
                user=user,
                site=site,
                is_active=True
            ).exists()
        
        return False


class CanManageSite(permissions.BasePermission):
    """
    Permission to check if user can manage a specific site.
    """
    
    def has_permission(self, request, view):
        """
        Check if user is authenticated.
        """
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        """
        Check if user can manage the site.
        """
        if not request.user.is_authenticated:
            return False
        
        # Superusers can manage everything
        if request.user.is_superuser:
            return True
        
        # Staff can manage everything
        if request.user.is_staff:
            return True
        
        user = request.user
        
        # Administrateurs peuvent tout gerer
        if user.has_global_access():
            return True
        
        # Superviseurs peuvent gerer tous les sites
        if user.has_site_global_access():
            return True
        
        # Autres roles ne peuvent pas gerer les sites
        return False


class HasRoleOnSite(permissions.BasePermission):
    """
    Permission to check if user has a specific role on a specific site.
    """
    
    def __init__(self, required_role, site_field='site'):
        self.required_role = required_role
        self.site_field = site_field
        super().__init__()
    
    def has_permission(self, request, view):
        """
        Check if user is authenticated.
        """
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        """
        Check if user has the required role on the object's site.
        """
        if not request.user.is_authenticated:
            return False
        
        # Superusers can access everything
        if request.user.is_superuser:
            return True
        
        # Staff can access everything
        if request.user.is_staff:
            return True
        
        # Get the site from the object
        site = getattr(obj, self.site_field, None)
        if not site:
            return True  # If no site, allow access
        
        user = request.user
        
        # Administrateurs ont un acces global
        if user.has_global_access():
            return True
        
        # Superviseurs ont un acces global par site
        if user.has_site_global_access():
            return True
        
        # Verifier si l'utilisateur a le role requis sur ce site
        from sitesmgmt.models import UserSiteAssignment
        return UserSiteAssignment.objects.filter(
            user=user,
            site=site,
            role__name=self.required_role,
            is_active=True
        ).exists()


class BaseAccountPermission(permissions.BasePermission):
    """
    Classe de base pour les permissions basées sur les rôles et permissions de l'app accounts.
    Cette classe fournit des méthodes utilitaires pour vérifier les permissions.
    """
    
    def has_operational_role(self, user, role_name, tenant_id=None, site_id=None):
        """
        Vérifier si l'utilisateur a un rôle opérationnel spécifique.
        """
        try:
            from sitesmgmt.models import UserSiteAssignment
            assignments = UserSiteAssignment.objects.filter(
                user=user,
                is_active=True
            )
            
            if tenant_id:
                assignments = assignments.filter(site__tenant_id=tenant_id)
            
            if site_id:
                assignments = assignments.filter(site_id=site_id)
            
            return assignments.filter(role__name=role_name).exists()
        except Exception as e:
            logger.error(f"Erreur lors de la vérification du rôle opérationnel: {e}")
            return False
    
    def has_permission_code(self, user, permission_code, tenant_id=None, site_id=None):
        """
        Vérifier si l'utilisateur a une permission spécifique.
        Vérifie d'abord le mapping hardcodé, puis les permissions via RolePermission en base de données.
        """
        try:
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
                role = assignment.role
                role_name = role.name
                
                # Mapping des rôles vers les permissions (pour compatibilité)
                if role_name == 'SITE_ADMIN':
                    return True
                elif role_name == 'SITE_MANAGER' and permission_code in ['weighing.read', 'weighing.create', 'weighing.update', 'product.read', 'product.create']:
                    return True
                elif role_name in ['SITE_OPERATOR', 'OPERATOR', 'OPERATEUR'] and permission_code in ['weighing.read', 'weighing.create', 'weighing.update', 'product.read']:
                    return True
                elif role_name == 'SITE_USER' and permission_code in ['weighing.read', 'product.read']:
                    return True
                
                # Vérifier les permissions via RolePermission en base de données
                try:
                    permission = Permission.objects.get(name=permission_code, is_active=True)
                    role_permission = RolePermission.objects.filter(
                        role=role,
                        permission=permission,
                        is_active=True
                    ).first()
                    
                    if role_permission:
                        # Vérifier le niveau d'accès (les valeurs sont en minuscules: 'read', 'write', 'admin')
                        if role_permission.access_level in ['read', 'write', 'admin']:
                            return True
                except Permission.DoesNotExist:
                    pass
                except Exception as e:
                    logger.warning(f"Erreur lors de la vérification de RolePermission: {e}")
            
            return False
        except Exception as e:
            logger.error(f"Erreur lors de la vérification de la permission: {e}")
            return False
