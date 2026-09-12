"""
Permissions pour la gestion de la plateforme multi-tenant.
"""
from rest_framework.permissions import BasePermission
from django.contrib.auth.models import Group
from .models import PlatformRole


class IsPlatformSuperAdmin(BasePermission):
    """
    Permission pour les super administrateurs de la plateforme.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Les superusers ont automatiquement accès
        if request.user.is_superuser:
            return True
        
        # Vérifier si l'utilisateur a le rôle PLATFORM_SUPER_ADMIN
        return self._has_platform_role(request.user, 'PLATFORM_SUPER_ADMIN')
    
    def _has_platform_role(self, user, role_name):
        """Vérifier si l'utilisateur a un rôle de plateforme spécifique."""
        # Les superusers ont tous les rôles
        if user.is_superuser:
            return True
            
        try:
            platform_role = PlatformRole.objects.get(name=role_name, is_active=True)
            group_name = f"platform_{role_name.lower()}"
            return user.groups.filter(name=group_name).exists()
        except PlatformRole.DoesNotExist:
            return False


class IsPlatformAdmin(BasePermission):
    """
    Permission pour les administrateurs de la plateforme.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Les superusers et staff ont automatiquement accès
        if request.user.is_superuser or request.user.is_staff:
            return True
        
        # Vérifier les rôles de plateforme (SUPER_ADMIN ou ADMIN)
        platform_roles = ['PLATFORM_SUPER_ADMIN', 'PLATFORM_ADMIN']
        return any(self._has_platform_role(request.user, role) for role in platform_roles)
    
    def _has_platform_role(self, user, role_name):
        """Vérifier si l'utilisateur a un rôle de plateforme spécifique."""
        # Les superusers ont tous les rôles
        if user.is_superuser:
            return True
            
        try:
            platform_role = PlatformRole.objects.get(name=role_name, is_active=True)
            group_name = f"platform_{role_name.lower()}"
            return user.groups.filter(name=group_name).exists()
        except PlatformRole.DoesNotExist:
            return False


class IsPlatformSupport(BasePermission):
    """
    Permission pour le support de la plateforme.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Les superusers et staff ont automatiquement accès
        if request.user.is_superuser or request.user.is_staff:
            return True
        
        # Vérifier les rôles de plateforme (SUPER_ADMIN, ADMIN ou SUPPORT)
        platform_roles = ['PLATFORM_SUPER_ADMIN', 'PLATFORM_ADMIN', 'PLATFORM_SUPPORT']
        return any(self._has_platform_role(request.user, role) for role in platform_roles)
    
    def _has_platform_role(self, user, role_name):
        """Vérifier si l'utilisateur a un rôle de plateforme spécifique."""
        # Les superusers ont tous les rôles
        if user.is_superuser:
            return True
            
        try:
            platform_role = PlatformRole.objects.get(name=role_name, is_active=True)
            group_name = f"platform_{role_name.lower()}"
            return user.groups.filter(name=group_name).exists()
        except PlatformRole.DoesNotExist:
            return False


class IsTenantOwner(BasePermission):
    """
    Permission pour les propriétaires de tenant.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Les superusers ont automatiquement accès
        if request.user.is_superuser:
            return True
        
        # Vérifier si l'utilisateur a le rôle TENANT_OWNER
        return self._has_platform_role(request.user, 'TENANT_OWNER')
    
    def _has_platform_role(self, user, role_name):
        """Vérifier si l'utilisateur a un rôle de plateforme spécifique."""
        # Les superusers ont tous les rôles
        if user.is_superuser:
            return True
            
        try:
            platform_role = PlatformRole.objects.get(name=role_name, is_active=True)
            group_name = f"platform_{role_name.lower()}"
            return user.groups.filter(name=group_name).exists()
        except PlatformRole.DoesNotExist:
            return False


class IsTenantAdmin(BasePermission):
    """
    Permission pour les administrateurs de tenant.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Les superusers et staff ont automatiquement accès
        if request.user.is_superuser or request.user.is_staff:
            return True
        
        # Vérifier les rôles de tenant (OWNER ou ADMIN)
        tenant_roles = ['TENANT_OWNER', 'TENANT_ADMIN']
        return any(self._has_platform_role(request.user, role) for role in tenant_roles)
    
    def _has_platform_role(self, user, role_name):
        """Vérifier si l'utilisateur a un rôle de plateforme spécifique."""
        # Les superusers ont tous les rôles
        if user.is_superuser:
            return True
            
        try:
            platform_role = PlatformRole.objects.get(name=role_name, is_active=True)
            group_name = f"platform_{role_name.lower()}"
            return user.groups.filter(name=group_name).exists()
        except PlatformRole.DoesNotExist:
            return False


class IsTenantManager(BasePermission):
    """
    Permission pour les gestionnaires de tenant.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Les superusers et staff ont automatiquement accès
        if request.user.is_superuser or request.user.is_staff:
            return True
        
        # Vérifier les rôles de tenant (OWNER, ADMIN ou MANAGER)
        tenant_roles = ['TENANT_OWNER', 'TENANT_ADMIN', 'TENANT_MANAGER']
        return any(self._has_platform_role(request.user, role) for role in tenant_roles)
    
    def _has_platform_role(self, user, role_name):
        """Vérifier si l'utilisateur a un rôle de plateforme spécifique."""
        # Les superusers ont tous les rôles
        if user.is_superuser:
            return True
            
        try:
            platform_role = PlatformRole.objects.get(name=role_name, is_active=True)
            group_name = f"platform_{role_name.lower()}"
            return user.groups.filter(name=group_name).exists()
        except PlatformRole.DoesNotExist:
            return False


class CanManageTenant(BasePermission):
    """
    Permission pour gérer les tenants (création, modification, suppression).
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Les superusers et staff ont automatiquement accès
        if request.user.is_superuser or request.user.is_staff:
            return True
        
        # Seuls les administrateurs de plateforme peuvent gérer les tenants
        platform_roles = ['PLATFORM_SUPER_ADMIN', 'PLATFORM_ADMIN']
        return any(self._has_platform_role(request.user, role) for role in platform_roles)
    
    def _has_platform_role(self, user, role_name):
        """Vérifier si l'utilisateur a un rôle de plateforme spécifique."""
        # Les superusers ont tous les rôles
        if user.is_superuser:
            return True
            
        try:
            platform_role = PlatformRole.objects.get(name=role_name, is_active=True)
            group_name = f"platform_{role_name.lower()}"
            return user.groups.filter(name=group_name).exists()
        except PlatformRole.DoesNotExist:
            return False


class CanCreateTenant(BasePermission):
    """
    Permission pour créer des tenants.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Les superusers et staff ont automatiquement accès
        if request.user.is_superuser or request.user.is_staff:
            return True
        
        # Seuls les administrateurs de plateforme peuvent créer des tenants
        platform_roles = ['PLATFORM_SUPER_ADMIN', 'PLATFORM_ADMIN']
        return any(self._has_platform_role(request.user, role) for role in platform_roles)
    
    def _has_platform_role(self, user, role_name):
        """Vérifier si l'utilisateur a un rôle de plateforme spécifique."""
        # Les superusers ont tous les rôles
        if user.is_superuser:
            return True
            
        try:
            platform_role = PlatformRole.objects.get(name=role_name, is_active=True)
            group_name = f"platform_{role_name.lower()}"
            return user.groups.filter(name=group_name).exists()
        except PlatformRole.DoesNotExist:
            return False


class CanAccessPlatformAudit(BasePermission):
    """
    Permission pour accéder aux logs d'audit de la plateforme.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Les superusers ont automatiquement accès
        if request.user.is_superuser:
            return True
        
        # Seuls les super administrateurs peuvent accéder aux logs d'audit
        return self._has_platform_role(request.user, 'PLATFORM_SUPER_ADMIN')
    
    def _has_platform_role(self, user, role_name):
        """Vérifier si l'utilisateur a un rôle de plateforme spécifique."""
        # Les superusers ont tous les rôles
        if user.is_superuser:
            return True
            
        try:
            platform_role = PlatformRole.objects.get(name=role_name, is_active=True)
            group_name = f"platform_{role_name.lower()}"
            return user.groups.filter(name=group_name).exists()
        except PlatformRole.DoesNotExist:
            return False


def has_platform_role(user, role_name):
    """
    Fonction utilitaire pour vérifier si un utilisateur a un rôle de plateforme.
    """
    try:
        platform_role = PlatformRole.objects.get(name=role_name, is_active=True)
        group_name = f"platform_{role_name.lower()}"
        return user.groups.filter(name=group_name).exists()
    except PlatformRole.DoesNotExist:
        return False


def get_user_platform_roles(user):
    """
    Récupérer tous les rôles de plateforme d'un utilisateur.
    """
    platform_roles = []
    for group in user.groups.all():
        if group.name.startswith('platform_'):
            role_name = group.name.replace('platform_', '').upper()
            try:
                platform_role = PlatformRole.objects.get(name=role_name, is_active=True)
                platform_roles.append(platform_role)
            except PlatformRole.DoesNotExist:
                continue
    return platform_roles


def assign_platform_role(user, role_name, assigned_by=None):
    """
    Assigner un rôle de plateforme à un utilisateur.
    """
    try:
        platform_role = PlatformRole.objects.get(name=role_name, is_active=True)
        group_name = f"platform_{role_name.lower()}"
        group, created = Group.objects.get_or_create(name=group_name)
        user.groups.add(group)
        
        # Logger l'action
        from .models import PlatformAuditLog
        PlatformAuditLog.objects.create(
            user=assigned_by or user,
            action='ROLE_ASSIGNED',
            resource_type='user',
            resource_id=user.id,
            resource_name=user.username,
            details={
                'assigned_user': user.username,
                'role': role_name,
                'assigned_by': assigned_by.username if assigned_by else 'system'
            }
        )
        
        return True
    except PlatformRole.DoesNotExist:
        return False


def remove_platform_role(user, role_name, removed_by=None):
    """
    Retirer un rôle de plateforme d'un utilisateur.
    """
    try:
        platform_role = PlatformRole.objects.get(name=role_name, is_active=True)
        group_name = f"platform_{role_name.lower()}"
        group = Group.objects.get(name=group_name)
        user.groups.remove(group)
        
        # Logger l'action
        from .models import PlatformAuditLog
        PlatformAuditLog.objects.create(
            user=removed_by or user,
            action='ROLE_REMOVED',
            resource_type='user',
            resource_id=user.id,
            resource_name=user.username,
            details={
                'removed_user': user.username,
                'role': role_name,
                'removed_by': removed_by.username if removed_by else 'system'
            }
        )
        
        return True
    except (PlatformRole.DoesNotExist, Group.DoesNotExist):
        return False
