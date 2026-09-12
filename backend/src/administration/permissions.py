"""
Permissions spécifiques au module d'administration.
"""
from core.permissions import BaseRolePermission, HasPermission, HasAnyPermission
from rest_framework.permissions import IsAuthenticated


class AdministrationPermissionMixin:
    """
    Mixin pour les permissions d'administration.
    """
    
    def get_permissions(self):
        """
        Définir les permissions selon l'action.
        """
        if self.action == 'list':
            permission_classes = [IsAuthenticated, HasPermission('user.read')]
        elif self.action == 'retrieve':
            permission_classes = [IsAuthenticated, HasPermission('user.read')]
        elif self.action == 'create':
            permission_classes = [IsAuthenticated, HasPermission('user.create')]
        elif self.action == 'update':
            permission_classes = [IsAuthenticated, HasPermission('user.update')]
        elif self.action == 'partial_update':
            permission_classes = [IsAuthenticated, HasPermission('user.update')]
        elif self.action == 'destroy':
            permission_classes = [IsAuthenticated, HasPermission('user.delete')]
        elif self.action == 'assign_roles':
            permission_classes = [IsAuthenticated, HasPermission('user.assign_roles')]
        elif self.action == 'remove_roles':
            permission_classes = [IsAuthenticated, HasPermission('user.remove_roles')]
        else:
            permission_classes = [IsAuthenticated]
        
        return [permission() for permission in permission_classes]


class CanManageUsers(BaseRolePermission):
    """
    Permission pour gérer les utilisateurs.
    """
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        if request.method in ['GET', 'HEAD', 'OPTIONS']:
            return self.has_permission_code(request.user, 'user.read', tenant_id, site_id)
        elif request.method == 'POST':
            return self.has_permission_code(request.user, 'user.create', tenant_id, site_id)
        elif request.method in ['PUT', 'PATCH']:
            return self.has_permission_code(request.user, 'user.update', tenant_id, site_id)
        elif request.method == 'DELETE':
            return self.has_permission_code(request.user, 'user.delete', tenant_id, site_id)
        
        return False


class CanAssignRoles(BaseRolePermission):
    """
    Permission pour assigner des rôles aux utilisateurs.
    """
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        return self.has_permission_code(request.user, 'user.assign_roles', tenant_id, site_id)


class CanManageRoles(BaseRolePermission):
    """
    Permission pour gérer les rôles.
    """
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        if request.method in ['GET', 'HEAD', 'OPTIONS']:
            return self.has_permission_code(request.user, 'role.read', tenant_id, site_id)
        elif request.method == 'POST':
            return self.has_permission_code(request.user, 'role.create', tenant_id, site_id)
        elif request.method in ['PUT', 'PATCH']:
            return self.has_permission_code(request.user, 'role.update', tenant_id, site_id)
        elif request.method == 'DELETE':
            return self.has_permission_code(request.user, 'role.delete', tenant_id, site_id)
        
        return False


class CanManagePermissions(BaseRolePermission):
    """
    Permission pour gérer les permissions.
    """
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        if request.method in ['GET', 'HEAD', 'OPTIONS']:
            return self.has_permission_code(request.user, 'permission.read', tenant_id, site_id)
        elif request.method == 'POST':
            return self.has_permission_code(request.user, 'permission.create', tenant_id, site_id)
        elif request.method in ['PUT', 'PATCH']:
            return self.has_permission_code(request.user, 'permission.update', tenant_id, site_id)
        elif request.method == 'DELETE':
            return self.has_permission_code(request.user, 'permission.delete', tenant_id, site_id)
        
        return False


class CanViewAuditLogs(BaseRolePermission):
    """
    Permission pour voir les logs d'audit.
    """
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        return self.has_permission_code(request.user, 'audit.read', tenant_id, site_id)


class CanManageSystemSettings(BaseRolePermission):
    """
    Permission pour gérer les paramètres système.
    """
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        if request.method in ['GET', 'HEAD', 'OPTIONS']:
            return self.has_permission_code(request.user, 'settings.read', tenant_id, site_id)
        elif request.method in ['PUT', 'PATCH']:
            return self.has_permission_code(request.user, 'settings.update', tenant_id, site_id)
        
        return False
