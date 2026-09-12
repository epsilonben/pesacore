"""
Vues pour la gestion des permissions et rôles.
Les vues principales sont maintenant dans accounts.permission_views.
Ce fichier est conservé pour la compatibilité mais les vues sont redirigées.
"""
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model

from .models import UserRole, PermissionLog
from accounts.permission_views import (
    PermissionViewSet as AccountsPermissionViewSet,
    RoleViewSet as AccountsRoleViewSet,
    RolePermissionViewSet as AccountsRolePermissionViewSet,
    UserRoleViewSet as AccountsUserRoleViewSet,
    PermissionLogViewSet as AccountsPermissionLogViewSet,
    UserPermissionViewSet as AccountsUserPermissionViewSet
)

User = get_user_model()

# Redirection vers les vues dans accounts
PermissionViewSet = AccountsPermissionViewSet
RoleViewSet = AccountsRoleViewSet
RolePermissionViewSet = AccountsRolePermissionViewSet
UserRoleViewSet = AccountsUserRoleViewSet
PermissionLogViewSet = AccountsPermissionLogViewSet
UserPermissionViewSet = AccountsUserPermissionViewSet