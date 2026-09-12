"""
URLs pour la gestion de la plateforme multi-tenant.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views
from .tenant_user_views import TenantUserViewSet, sync_tenant_users_to_roles_public
from .simple_user_views import create_simple_user, smart_user_handler, update_user, change_user_password, test_email_sending
from .debug_views import debug_tenant_users, debug_all_tenant_users

# Router pour les ViewSets
router = DefaultRouter()
router.register(r'tenant-users', TenantUserViewSet, basename='tenant-user')

app_name = 'platform'

urlpatterns = [
    # ============================================================================
    # GESTION DES TENANTS
    # ============================================================================
    
    # Liste et création des tenants
    path('tenants/', views.TenantListView.as_view(), name='tenant-list'),
    
    # Détail, modification et suppression d'un tenant
    path('tenants/<int:pk>/', views.TenantDetailView.as_view(), name='tenant-detail'),
    
    # Statistiques d'un tenant
    path('tenants/<int:tenant_id>/statistics/', views.tenant_statistics, name='tenant-statistics'),
    
    # Actions spécifiques sur les tenants
    path('tenants/<int:tenant_id>/deactivate/', views.deactivate_tenant, name='tenant-deactivate'),
    path('tenants/<int:tenant_id>/delete/', views.delete_tenant, name='tenant-delete'),
    path('tenants/<int:tenant_id>/dependencies/', views.tenant_dependencies, name='tenant-dependencies'),
    path('tenants/<int:tenant_id>/block/', views.block_tenant, name='tenant-block'),
    path('tenants/<int:tenant_id>/unblock/', views.unblock_tenant, name='tenant-unblock'),
    
    # ============================================================================
    # STATISTIQUES DE LA PLATEFORME
    # ============================================================================
    
    # Statistiques globales de la plateforme
    path('statistics/', views.platform_statistics, name='platform-statistics'),
    
    # ============================================================================
    # GESTION DES INVITATIONS
    # ============================================================================
    
    # Liste et création des invitations
    path('invitations/', views.TenantInvitationListView.as_view(), name='invitation-list'),
    
    # Accepter une invitation
    path('invitations/<str:token>/accept/', views.accept_invitation, name='accept-invitation'),
    
    # ============================================================================
    # ENDPOINTS DE DIAGNOSTIC
    # ============================================================================
    
    # Diagnostic des utilisateurs d'un tenant
    path('debug/tenant-users/<int:tenant_id>/', debug_tenant_users, name='debug-tenant-users'),
    
    # Diagnostic de tous les TenantUser
    path('debug/all-tenant-users/', debug_all_tenant_users, name='debug-all-tenant-users'),
    
    # Synchronisation des rôles (public pour les tests)
    path('sync-roles/', sync_tenant_users_to_roles_public, name='sync-roles-public'),
    
    # Test endpoint pour les utilisateurs de tenant
    path('test-tenant-users/<int:tenant_id>/', debug_tenant_users, name='test-tenant-users'),
    
    # Test d'envoi d'email
    path('test-email/', test_email_sending, name='test-email'),
    
    # ============================================================================
    # AUDIT ET LOGS
    # ============================================================================
    
    # Logs d'audit de la plateforme
    path('audit-logs/', views.PlatformAuditLogListView.as_view(), name='audit-log-list'),
    
    # ============================================================================
    # CONFIGURATION DE LA PLATEFORME
    # ============================================================================
    
    # Liste et création des configurations
    path('configurations/', views.PlatformConfigurationListView.as_view(), name='configuration-list'),
    
    # Détail, modification et suppression d'une configuration
    path('configurations/<int:pk>/', views.PlatformConfigurationDetailView.as_view(), name='configuration-detail'),
    
    # ============================================================================
    # RÔLES DE LA PLATEFORME
    # ============================================================================
    
    # Liste des rôles de la plateforme
    path('roles/', views.PlatformRoleListView.as_view(), name='role-list'),
    
    # ============================================================================
    # GESTION SIMPLE DES UTILISATEURS
    # ============================================================================
    
    # Liste des utilisateurs avec pagination et recherche
    path('users/', views.UserListView.as_view(), name='user-list'),
    
    # Création simple d'utilisateur (sans système de permissions complexe)
    path('create-user/', create_simple_user, name='create-simple-user'),
    
    # Gestion intelligente utilisateur (création ou sélection)
    path('smart-user/', smart_user_handler, name='smart-user'),
    
    # Modification d'un utilisateur existant
    path('users/<int:user_id>/', update_user, name='update-user'),
    
    # Changement de mot de passe d'un utilisateur
    path('users/<int:user_id>/change-password/', change_user_password, name='change-user-password'),
    
    # ============================================================================
    # ENDPOINTS UTILITAIRES
    # ============================================================================
    
    # Health check de la plateforme
    path('health/', views.platform_health_check, name='platform-health'),
    
    # Informations sur la version de la plateforme
    path('version/', views.platform_version, name='platform-version'),
]

# Ajouter les endpoints du router (tenant-users)
urlpatterns += router.urls
