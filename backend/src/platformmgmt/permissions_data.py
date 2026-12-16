"""
Définition des permissions détaillées pour tous les rôles de la plateforme.
Les modèles d'autorisation vivent dans accounts, pas dans weighing.
"""
from accounts.models import Permission, Role, RolePermission
from core.authorization_catalog import (
    ROLE_DEFINITIONS,
    ROLE_PERMISSIONS,
    SYSTEM_PERMISSION_CODES,
    build_display_name,
    infer_access_level,
    infer_category,
    permissions_for_role,
)
from platformmgmt.models import PlatformRole


# Conservé pour compatibilité d'import historique.
PLATFORM_PERMISSIONS = [
    (code, build_display_name(code), infer_category(code))
    for code in SYSTEM_PERMISSION_CODES
    if code.startswith('platform.') or code.startswith('tenant.')
]
TENANT_PERMISSIONS = [
    (code, build_display_name(code), infer_category(code))
    for code in SYSTEM_PERMISSION_CODES
    if code.startswith('tenant_') or code.startswith('site_management.')
]
SITE_PERMISSIONS = [
    (code, build_display_name(code), infer_category(code))
    for code in SYSTEM_PERMISSION_CODES
    if code.startswith('site.')
]
OPERATIONAL_PERMISSIONS = [
    (code, build_display_name(code), infer_category(code))
    for code in SYSTEM_PERMISSION_CODES
    if code.split('.')[0] in {
        'weighing', 'quality', 'quality_analysis', 'rejection',
        'ticket', 'ticket_generation', 'stock', 'statistics', 'export',
    }
]

ROLES_DEFINITION = {
    name: {
        **ROLE_DEFINITIONS[name],
        'permissions': list(ROLE_PERMISSIONS[name]),
        'access_level': 'admin' if name.endswith('ADMIN') or name.endswith('OWNER') else 'write',
    }
    for name in ROLE_DEFINITIONS
}


def create_permissions():
    """Créer les permissions manquantes sans écraser l'existant."""
    for perm_code in SYSTEM_PERMISSION_CODES:
        permission, created = Permission.objects.get_or_create(
            name=perm_code,
            defaults={
                'display_name': build_display_name(perm_code),
                'description': f'Permission système {perm_code}',
                'category': infer_category(perm_code),
                'default_access_level': infer_access_level(perm_code),
                'is_active': True,
            },
        )
        if created:
            print(f'Permission créée: {perm_code}')
        else:
            print(f'Permission conservée: {perm_code}')


def create_platform_roles():
    """Créer les rôles manquants sans supprimer ni réactiver l'existant."""
    for role_name, role_data in ROLE_DEFINITIONS.items():
        platform_role, created = PlatformRole.objects.get_or_create(
            name=role_name,
            defaults={
                'display_name': role_data['display_name'],
                'description': role_data['description'],
                'role_type': role_data['role_type'],
                'level': role_data['level'],
                'is_system_role': True,
                'is_active': True,
            },
        )
        if created:
            print(f'Rôle créé: {role_name}')

        django_role, role_created = Role.objects.get_or_create(
            name=role_name,
            defaults={
                'description': role_data['description'],
                'is_active': True,
            },
        )
        if role_created:
            print(f'Rôle Django créé: {role_name}')

        if not django_role.is_active:
            continue

        for perm_code in permissions_for_role(role_name):
            permission = Permission.objects.filter(name=perm_code).first()
            if permission is None:
                print(f'Permission non trouvée: {perm_code}')
                continue
            RolePermission.objects.get_or_create(
                role=django_role,
                permission=permission,
                defaults={'access_level': infer_access_level(perm_code)},
            )


def setup_platform_permissions():
    """Configuration complète des permissions de la plateforme."""
    print('Configuration des permissions de la plateforme...')
    create_permissions()
    create_platform_roles()
    print('Configuration des permissions terminée.')


if __name__ == '__main__':
    setup_platform_permissions()
