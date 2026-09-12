"""
Admin interface for accounts app.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User, UserSession, UserRole, Permission, RolePermission, Role
from weighing.models import PermissionLog


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Custom User admin interface.
    """
    list_display = [
        'username', 'first_name', 'last_name', 'email', 'phone',
        'is_active', 'is_staff', 'date_joined', 'last_login'
    ]
    
    list_filter = [
        'is_active', 'is_staff', 'is_superuser', 'groups',
        'date_joined'
    ]
    
    search_fields = ['username', 'first_name', 'last_name', 'email', 'phone']
    
    ordering = ['-date_joined']
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Informations personnelles'), {
            'fields': ('first_name', 'last_name', 'email', 'phone')
        }),
        (_('Permissions Django'), {
            'fields': (
                'is_active', 'is_staff', 'is_superuser', 'groups',
                'user_permissions'
            ),
        }),
        (_('Rôles personnalisés'), {
            'fields': ('user_roles_display',),
            'classes': ('collapse',)
        }),
        (_('Dates importantes'), {
            'fields': ('last_login', 'date_joined'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'first_name', 'last_name', 'email', 'phone', 'password1', 'password2'),
        }),
    )
    
    readonly_fields = ['last_login', 'date_joined', 'user_roles_display']
    
    def get_queryset(self, request):
        """
        Optimize queryset.
        """
        return super().get_queryset(request)
    
    def user_roles_display(self, obj):
        """
        Affiche les rôles personnalisés de l'utilisateur.
        """
        if obj.pk:
            user_roles = UserRole.objects.filter(user=obj, is_active=True).select_related('role')
            roles = [f"{ur.role.name} ({ur.role.display_name or ur.role.description})" for ur in user_roles]
            return ", ".join(roles) if roles else "Aucun rôle assigné"
        return "Sauvegardez d'abord l'utilisateur"
    user_roles_display.short_description = _('Rôles personnalisés')


@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    """
    Admin interface for UserSession model.
    """
    list_display = [
        'user', 'device_display_name', 'ip_address', 'location',
        'created_at', 'last_activity', 'is_active', 'is_expired'
    ]
    
    list_filter = ['is_active', 'device_type', 'created_at', 'last_activity']
    
    search_fields = ['user__username', 'user__email', 'device_name', 'ip_address']
    
    ordering = ['-last_activity']
    
    readonly_fields = ['id', 'session_key', 'created_at', 'last_activity', 'is_expired']
    
    fieldsets = (
        (None, {
            'fields': ('user', 'session_key', 'is_active')
        }),
        (_('Informations de l\'appareil'), {
            'fields': ('device_name', 'device_type', 'browser', 'os')
        }),
        (_('Localisation'), {
            'fields': ('ip_address', 'location')
        }),
        (_('Dates'), {
            'fields': ('created_at', 'last_activity', 'expires_at', 'is_expired'),
            'classes': ('collapse',)
        }),
    )
    
    def device_display_name(self, obj):
        """
        Display device name.
        """
        return obj.device_name or f"{obj.device_type} ({obj.browser})"
    device_display_name.short_description = _('Appareil')
    
    def is_expired(self, obj):
        """
        Display if session is expired.
        """
        return obj.is_expired()
    is_expired.boolean = True
    is_expired.short_description = _('Expiree')


# Gestion des utilisateurs - Permissions
@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    """Admin pour le modele Permission."""
    list_display = [
        'name', 'display_name', 'category', 'default_access_level', 'is_active', 'created_at'
    ]
    list_filter = ['is_active', 'category', 'default_access_level', 'created_at']
    search_fields = ['name', 'display_name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = [
        ('Informations generales', {
            'fields': ['name', 'display_name', 'description', 'category', 'default_access_level', 'is_active']
        }),
        ('Dates', {
            'fields': ['created_at', 'updated_at'],
            'classes': ('collapse',)
        }),
    ]
    ordering = ['category', 'name']


# Gestion des utilisateurs - Rôles
@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    """Admin pour le modele Role."""
    list_display = [
        'name', 'description', 'is_active', 'created_at'
    ]
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = [
        ('Informations generales', {
            'fields': ['name', 'description', 'is_active']
        }),
        ('Dates', {
            'fields': ['created_at', 'updated_at'],
            'classes': ('collapse',)
        }),
    ]
    ordering = ['name']


# Gestion des utilisateurs - Permissions de rôles
@admin.register(RolePermission)
class RolePermissionAdmin(admin.ModelAdmin):
    """Admin pour le modele RolePermission."""
    list_display = [
        'role', 'permission', 'access_level', 'granted_at', 'granted_by'
    ]
    list_filter = ['access_level', 'granted_at', 'granted_by']
    search_fields = ['role__name', 'permission__name']
    readonly_fields = ['granted_at']
    fieldsets = [
        ('Role et permission', {
            'fields': ['role', 'permission', 'access_level']
        }),
        ('Audit', {
            'fields': ['granted_by', 'granted_at'],
            'classes': ('collapse',)
        }),
    ]
    ordering = ['role__name', 'permission__name']


# Gestion des utilisateurs - Rôles utilisateurs
@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    """Admin pour le modele UserRole."""
    list_display = [
        'user', 'role', 'is_active', 'assigned_at', 'expires_at', 'assigned_by'
    ]
    list_filter = ['is_active', 'assigned_at', 'expires_at', 'role']
    search_fields = ['user__username', 'role__name', 'assigned_by__username']
    readonly_fields = ['assigned_at']
    fieldsets = [
        ('Utilisateur et role', {
            'fields': ['user', 'role', 'is_active']
        }),
        ('Assignation', {
            'fields': ['assigned_by', 'assigned_at', 'expires_at']
        }),
    ]
    ordering = ['-assigned_at']


# Gestion des utilisateurs - Logs de permissions
@admin.register(PermissionLog)
class PermissionLogAdmin(admin.ModelAdmin):
    """Admin pour le modele PermissionLog."""
    list_display = [
        'user', 'action', 'target_user', 'permission', 'created_at'
    ]
    list_filter = ['action', 'created_at']
    search_fields = ['user__username', 'target_user__username', 'action']
    readonly_fields = ['created_at']
    fieldsets = [
        ('Utilisateur et action', {
            'fields': ['user', 'action', 'target_user']
        }),
        ('Permission', {
            'fields': ['permission']
        }),
        ('Contexte', {
            'fields': ['ip_address', 'user_agent', 'created_at']
        }),
    ]
    ordering = ['-created_at']
