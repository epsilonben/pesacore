"""
Admin interface pour la gestion des utilisateurs et permissions.
"""
from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import UserRole, PermissionLog
from accounts.models import Role, Permission, RolePermission


# Configuration du site admin pour le regroupement
class PermissionAdminSite(admin.AdminSite):
    site_header = "Gestion des utilisateurs et permissions"
    site_title = "Gestion utilisateurs"
    index_title = "Administration des utilisateurs et permissions"


# Les modèles Permission, Role et RolePermission sont maintenant gérés dans accounts.admin
# et n'apparaissent plus dans l'admin de weighing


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
        ('Dates', {
            'fields': ['created_at', 'updated_at'],
            'classes': ('collapse',)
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
