from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserSessionViewSet, device_info_api
from .user_views import UserViewSet
from .permission_views import (
    PermissionViewSet, RoleViewSet, RolePermissionViewSet,
    UserRoleViewSet, PermissionLogViewSet, UserPermissionViewSet
)

router = DefaultRouter()
router.register(r'sessions', UserSessionViewSet, basename='usersession')
router.register(r'', UserViewSet, basename='user')

# Router pour les permissions et rôles
permission_router = DefaultRouter()
permission_router.register(r'permissions', PermissionViewSet, basename='permissions')
permission_router.register(r'roles', RoleViewSet, basename='roles')
permission_router.register(r'role-permissions', RolePermissionViewSet, basename='role-permissions')
permission_router.register(r'user-roles', UserRoleViewSet, basename='user-roles')
permission_router.register(r'permission-logs', PermissionLogViewSet, basename='permission-logs')
permission_router.register(r'user-permissions', UserPermissionViewSet, basename='user-permissions')

urlpatterns = [
    path('', include(router.urls)),
    path('device-info/', device_info_api, name='device-info'),
    path('permissions/', include(permission_router.urls)),
]