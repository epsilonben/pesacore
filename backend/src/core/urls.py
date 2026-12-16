"""
URL configuration for Pesacore API.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenBlacklistView,
)

from core.views import HealthCheckView, cors_test
from accounts import views as accounts_views
from accounts.user_views import UserViewSet

urlpatterns = [
    # Health check
    path('health/', HealthCheckView.as_view(), name='health'),
    path('api/health/', HealthCheckView.as_view(), name='health-api'),
    
    # CORS test endpoint
    path('api/cors-test/', cors_test, name='cors-test'),
    
    # Admin
    path('admin/', admin.site.urls),
    
    # API v1
    path('api/v1/', include([
        # Auth
        path('auth/', include('authentication.urls')),
        
        # User Sessions management
        path('user-sessions/', include('accounts.urls')),
        
        # Users management (deplace au niveau principal) - Temporairement commente
        # path('users/', include([
        #     path('', accounts_views.UserListView.as_view(), name='user-list'),
        #     path('<int:pk>/', accounts_views.UserDetailView.as_view(), name='user-detail'),
        #     path('<int:pk>/update/', accounts_views.UserUpdateView.as_view(), name='user-update'),
        #     path('<int:user_id>/block/', accounts_views.block_user, name='user-block'),
        #     path('<int:user_id>/unblock/', accounts_views.unblock_user, name='user-unblock'),
        #     path('<int:user_id>/reset-password/', accounts_views.reset_password, name='user-reset-password'),
        # ])),
        
        # Sites management
        path('sites/', include('sitesmgmt.urls')),
        
        # Weighing
        path('weighing/', include('weighing.urls')),
        
        # Pont Bascule
        path('pont-bascule/', include('pont_bascule.urls')),
        
        # Notifications
        path('notifications/', include('notifications.urls')),
        
        # Backend assignations (nouveau)
        path('admin/', include('administration.urls')),
        
        # Platform management (tenants, platform users, etc.)
        path('platform/', include('platformmgmt.urls')),

        # Site public (demandes d'accès / contact)
        path('public/', include('public_site.urls')),
        
        # Users management (direct)
        path('users/', include([
            path('', UserViewSet.as_view({'get': 'list', 'post': 'create'}), name='user-list'),
            path('<int:pk>/', UserViewSet.as_view({'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy'}), name='user-detail'),
            path('<int:pk>/block/', UserViewSet.as_view({'post': 'block'}), name='user-block'),
            path('<int:pk>/unblock/', UserViewSet.as_view({'post': 'unblock'}), name='user-unblock'),
            path('<int:pk>/reset-password/', UserViewSet.as_view({'post': 'reset_password'}), name='user-reset-password'),
            path('<int:pk>/force-password-change/', UserViewSet.as_view({'post': 'force_password_change'}), name='user-force-password-change'),
            path('<int:pk>/login-history/', UserViewSet.as_view({'get': 'login_history'}), name='user-login-history'),
            path('<int:pk>/audit-logs/', UserViewSet.as_view({'get': 'audit_logs'}), name='user-audit-logs'),
            path('roles/', UserViewSet.as_view({'get': 'roles'}), name='user-roles'),
        ])),
        
        # Permissions and Roles management (moved to accounts)
        path('permissions/', include('accounts.permission_urls')),
        
        # Settings
        path('settings/', include('settings.urls')),
        
        # Villes de Côte d'Ivoire
        path('villes-ci/', include('settings.villes_urls')),
    ])),
    
    # API Schema
    path('api/schema/', SpectacularAPIView.as_view(permission_classes=[IsAuthenticated]), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema', permission_classes=[IsAuthenticated]), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema', permission_classes=[IsAuthenticated]), name='redoc'),
]

# Debug toolbar for development (optional)
if settings.DEBUG:
    try:
        import debug_toolbar
        urlpatterns = [
            path('__debug__/', include(debug_toolbar.urls)),
        ] + urlpatterns
    except ImportError:
        # debug_toolbar not installed, skip
        pass
    
    # Serve static files in development
    from django.conf.urls.static import static
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) 