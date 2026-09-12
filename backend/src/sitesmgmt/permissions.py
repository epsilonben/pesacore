"""
Permissions spécifiques au module de gestion des sites.
"""
from core.permissions import BaseRolePermission, HasPermission
from rest_framework.permissions import IsAuthenticated


class SitePermissionMixin:
    """
    Mixin pour les permissions de gestion des sites.
    """
    
    def get_permissions(self):
        """
        Définir les permissions selon l'action.
        """
        if self.action == 'list':
            permission_classes = [IsAuthenticated, HasPermission('site.read')]
        elif self.action == 'retrieve':
            permission_classes = [IsAuthenticated, HasPermission('site.read')]
        elif self.action == 'create':
            permission_classes = [IsAuthenticated, HasPermission('site.create')]
        elif self.action == 'update':
            permission_classes = [IsAuthenticated, HasPermission('site.update')]
        elif self.action == 'partial_update':
            permission_classes = [IsAuthenticated, HasPermission('site.update')]
        elif self.action == 'destroy':
            permission_classes = [IsAuthenticated, HasPermission('site.delete')]
        elif self.action == 'assign_users':
            permission_classes = [IsAuthenticated, HasPermission('site.assign_users')]
        elif self.action == 'manage_roles':
            permission_classes = [IsAuthenticated, HasPermission('site.manage_roles')]
        else:
            permission_classes = [IsAuthenticated]
        
        return [permission() for permission in permission_classes]


class CanManageSites(BaseRolePermission):
    """
    Permission pour gérer les sites.
    """
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        if request.method in ['GET', 'HEAD', 'OPTIONS']:
            return self.has_permission_code(request.user, 'site.read', tenant_id, site_id)
        elif request.method == 'POST':
            return self.has_permission_code(request.user, 'site.create', tenant_id, site_id)
        elif request.method in ['PUT', 'PATCH']:
            return self.has_permission_code(request.user, 'site.update', tenant_id, site_id)
        elif request.method == 'DELETE':
            return self.has_permission_code(request.user, 'site.delete', tenant_id, site_id)
        
        return False


class CanAssignUsersToSite(BaseRolePermission):
    """
    Permission pour assigner des utilisateurs à un site.
    """
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        return self.has_permission_code(request.user, 'site.assign_users', tenant_id, site_id)


class CanManageSiteRoles(BaseRolePermission):
    """
    Permission pour gérer les rôles sur un site.
    """
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        return self.has_permission_code(request.user, 'site.manage_roles', tenant_id, site_id)


class CanViewSiteStatistics(BaseRolePermission):
    """
    Permission pour voir les statistiques d'un site.
    """
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        return self.has_permission_code(request.user, 'site.statistics', tenant_id, site_id)