"""
URLs pour la gestion des permissions
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .permission_management_views import (
    PermissionManagementViewSet,
    RoleManagementViewSet,
    RolePermissionManagementViewSet,
    PermissionManagementStatsViewSet
)

router = DefaultRouter()
router.register(r'permissions', PermissionManagementViewSet, basename='permission-management')
router.register(r'roles', RoleManagementViewSet, basename='role-management')
router.register(r'role-permissions', RolePermissionManagementViewSet, basename='role-permission-management')
router.register(r'stats', PermissionManagementStatsViewSet, basename='permission-management-stats')

urlpatterns = [
    path('management/', include(router.urls)),
]
