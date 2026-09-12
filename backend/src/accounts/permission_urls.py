"""
URLs pour la gestion des permissions et rôles dans accounts.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .permission_views import (
    PermissionViewSet, RoleViewSet, RolePermissionViewSet,
    UserRoleViewSet, PermissionLogViewSet, UserPermissionViewSet
)

# Router pour les ViewSets
router = DefaultRouter()
router.register(r'permissions', PermissionViewSet, basename='permission')
router.register(r'roles', RoleViewSet, basename='role')
router.register(r'role-permissions', RolePermissionViewSet, basename='role-permission')
router.register(r'user-roles', UserRoleViewSet, basename='user-role')
router.register(r'permission-logs', PermissionLogViewSet, basename='permission-log')
router.register(r'user-permissions', UserPermissionViewSet, basename='user-permission')

urlpatterns = [
    path('', include(router.urls)),
]
