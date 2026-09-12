from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    UserSiteAssignmentViewSet, 
    UserSiteSessionViewSet, AuditLogViewSet,
    UserSessionViewSet, send_welcome_email, get_user_sessions, bulk_create_sessions,
    reset_password
)
from accounts.user_views import UserViewSet

# URLs pour les assignations utilisateur-site
user_assignments_router = DefaultRouter()
user_assignments_router.register(
    r'assignments', 
    UserSiteAssignmentViewSet, 
    basename='user-site-assignment'
)

# URLs pour les sessions utilisateur-site
user_sessions_router = DefaultRouter()
user_sessions_router.register(
    r'sessions', 
    UserSiteSessionViewSet, 
    basename='user-site-session'
)

urlpatterns = [
    # Endpoints pour la gestion des utilisateurs
    path('users/', include([
        path('', UserViewSet.as_view({'get': 'list', 'post': 'create'}), name='user-list'),
        path('<int:pk>/', UserViewSet.as_view({'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy'}), name='user-detail'),
        path('<int:pk>/block/', UserViewSet.as_view({'post': 'block'}), name='user-block'),
        path('<int:pk>/unblock/', UserViewSet.as_view({'post': 'unblock'}), name='user-unblock'),
        path('<int:pk>/reset-password/', UserViewSet.as_view({'post': 'reset_password'}), name='user-reset-password'),
        path('<int:pk>/force-password-change/', UserViewSet.as_view({'post': 'force_password_change'}), name='user-force-password-change'),
        path('roles/', UserViewSet.as_view({'get': 'roles'}), name='user-roles'),
    ])),
    
    # Endpoints unifies pour les assignations utilisateur-site
    path('users/<int:user_id>/assignments/', include([
        # CRUD complet des assignations
        path('', UserSiteAssignmentViewSet.as_view({
            'get': 'list',
            'post': 'create'
        }), name='user-assignments'),
        
        # Details et modification d'une assignation
        path('<int:pk>/', UserSiteAssignmentViewSet.as_view({
            'get': 'retrieve',
            'put': 'update',
            'patch': 'partial_update',
            'delete': 'destroy'
        }), name='user-assignment-detail'),
        
        # Actions speciales
        path('<int:pk>/set-default/', UserSiteAssignmentViewSet.as_view({
            'post': 'set_default'
        }), name='user-assignment-set-default'),
        
        path('<int:pk>/activate/', UserSiteAssignmentViewSet.as_view({
            'post': 'activate'
        }), name='user-assignment-activate'),
    ])),
    
    # Endpoints pour les sessions utilisateur-site
    path('users/<int:user_id>/sessions/', include([
        path('', include(user_sessions_router.urls)),
    ])),
    
    # Endpoints pour les logs d'audit
    path('users/<int:user_id>/audit-logs/', AuditLogViewSet.as_view({
        'get': 'list',
    }), name='admin-user-audit-logs'),
    path('users/<int:user_id>/audit-logs/<int:pk>/', AuditLogViewSet.as_view({
        'get': 'retrieve',
    }), name='admin-user-audit-log-detail'),
    
    # Sessions utilisateur (nouvelles fonctionnalites)
    path('sessions/', include([
        path('', UserSessionViewSet.as_view({'get': 'list', 'post': 'create'}), name='session-list'),
        path('<int:pk>/', UserSessionViewSet.as_view({'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy'}), name='session-detail'),
        path('<int:pk>/update-permission/', UserSessionViewSet.as_view({'post': 'update_permission'}), name='session-update-permission'),
        path('<int:pk>/activate/', UserSessionViewSet.as_view({'post': 'activate'}), name='session-activate'),
        path('user-summary/', UserSessionViewSet.as_view({'get': 'user_summary'}), name='session-user-summary'),
        path('user/<int:user_id>/', get_user_sessions, name='user-sessions'),
        path('user/<int:user_id>/bulk-create/', bulk_create_sessions, name='bulk-create-sessions'),
    ])),
    
    # Emails de bienvenue
    path('welcome-emails/', include([
        path('send/', send_welcome_email, name='send-welcome-email'),
    ])),
    
    # Reinitialisation de mot de passe
    path('reset-password/', reset_password, name='reset-password'),
]
