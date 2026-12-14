"""Détection administrateur plateforme (rôles + staff)."""
from core.permissions import BaseRolePermission

_platform_perm = BaseRolePermission()
_PLATFORM_ROLES = ('PLATFORM_SUPER_ADMIN', 'PLATFORM_ADMIN', 'PLATFORM_SUPPORT')


def is_platform_user(user) -> bool:
    if not user or not getattr(user, 'is_authenticated', False):
        return False
    if getattr(user, 'is_superuser', False) or getattr(user, 'is_staff', False):
        return True
    return any(_platform_perm.has_platform_role(user, role) for role in _PLATFORM_ROLES)