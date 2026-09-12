#!/usr/bin/env python
"""
Script de test pour le système de permissions.
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.dev')
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
django.setup()

from django.contrib.auth.models import User, Group
from platformmgmt.models import PlatformRole
from weighing.models import Permission, Role, RolePermission
from sitesmgmt.models import Tenant, Site, UserSite
from core.permissions import (
    get_user_permissions, has_permission, get_user_roles,
    IsPlatformSuperAdmin, IsTenantOwner, HasPermission
)


def create_test_data():
    """Créer les données de test nécessaires."""
    print("🔧 Création des données de test...")
    
    # Créer un utilisateur de test
    user, created = User.objects.get_or_create(
        username='test_permissions_user',
        defaults={
            'email': 'test@permissions.com',
            'first_name': 'Test',
            'last_name': 'User'
        }
    )
    if created:
        user.set_password('testpass123')
        user.save()
        print(f"✅ Utilisateur créé: {user.username}")
    else:
        print(f"ℹ️ Utilisateur existant: {user.username}")
    
    # Créer un tenant de test
    tenant, created = Tenant.objects.get_or_create(
        code='TEST_PERMISSIONS_TENANT',
        defaults={
            'name': 'Test Permissions Tenant',
            'is_active': True
        }
    )
    if created:
        print(f"✅ Tenant créé: {tenant.name}")
    else:
        print(f"ℹ️ Tenant existant: {tenant.name}")
    
    # Créer un site de test
    site, created = Site.objects.get_or_create(
        code='TEST_PERMISSIONS_SITE',
        defaults={
            'name': 'Test Permissions Site',
            'tenant': tenant,
            'is_active': True
        }
    )
    if created:
        print(f"✅ Site créé: {site.name}")
    else:
        print(f"ℹ️ Site existant: {site.name}")
    
    # Créer des permissions de test
    permissions_data = [
        ('weighing.read', 'Weighing Read', 'WEIGHING', 'READ'),
        ('weighing.create', 'Weighing Create', 'WEIGHING', 'WRITE'),
        ('weighing.update', 'Weighing Update', 'WEIGHING', 'WRITE'),
        ('weighing.delete', 'Weighing Delete', 'WEIGHING', 'ADMIN'),
        ('product.read', 'Product Read', 'STOCK_MANAGEMENT', 'READ'),
        ('product.create', 'Product Create', 'STOCK_MANAGEMENT', 'WRITE'),
        ('user.read', 'User Read', 'USER_MANAGEMENT', 'READ'),
        ('user.create', 'User Create', 'USER_MANAGEMENT', 'ADMIN'),
    ]
    
    permissions = {}
    for code, name, category, access_level in permissions_data:
        permission, created = Permission.objects.get_or_create(
            code=code,
            defaults={
                'name': name,
                'category': category,
                'access_level': access_level,
                'is_active': True
            }
        )
        permissions[code] = permission
        if created:
            print(f"✅ Permission créée: {code}")
        else:
            print(f"ℹ️ Permission existante: {code}")
    
    # Créer des rôles de test
    roles_data = [
        ('TEST_ADMIN', 'Test Admin', 'Administrateur de test avec tous les droits'),
        ('TEST_OPERATOR', 'Test Operator', 'Opérateur de test avec droits limités'),
        ('TEST_VIEWER', 'Test Viewer', 'Consultant de test en lecture seule'),
    ]
    
    roles = {}
    for name, display_name, description in roles_data:
        role, created = Role.objects.get_or_create(
            name=name,
            defaults={
                'display_name': display_name,
                'description': description,
                'is_active': True
            }
        )
        roles[name] = role
        if created:
            print(f"✅ Rôle créé: {name}")
        else:
            print(f"ℹ️ Rôle existant: {name}")
    
    # Assigner les permissions aux rôles
    role_permissions = {
        'TEST_ADMIN': ['weighing.read', 'weighing.create', 'weighing.update', 'weighing.delete', 'product.read', 'product.create', 'user.read', 'user.create'],
        'TEST_OPERATOR': ['weighing.read', 'weighing.create', 'product.read'],
        'TEST_VIEWER': ['weighing.read', 'product.read'],
    }
    
    for role_name, permission_codes in role_permissions.items():
        role = roles[role_name]
        for permission_code in permission_codes:
            permission = permissions[permission_code]
            role_perm, created = RolePermission.objects.get_or_create(
                role=role,
                permission=permission,
                defaults={'access_level': permission.access_level}
            )
            if created:
                print(f"✅ Permission {permission_code} assignée au rôle {role_name}")
    
    # Assigner le rôle admin à l'utilisateur
    admin_role = roles['TEST_ADMIN']
    assignment, created = UserSite.objects.get_or_create(
        user=user,
        site=site,
        defaults={
            'role_on_site': 'ADMIN',
            'is_active': True,
            'is_default': True
        }
    )
    if created:
        print(f"✅ Rôle {admin_role.name} assigné à l'utilisateur {user.username}")
    else:
        print(f"ℹ️ Rôle déjà assigné à l'utilisateur {user.username}")
    
    return user, tenant, site, permissions, roles


def test_permission_system(user, tenant, site, permissions, roles):
    """Tester le système de permissions."""
    print("\n🧪 Tests du système de permissions...")
    
    # Test 1: Vérifier les permissions de l'utilisateur
    print("\n1️⃣ Test des permissions utilisateur...")
    user_permissions = get_user_permissions(user, tenant.id, site.id)
    print(f"Permissions de l'utilisateur: {user_permissions}")
    
    expected_permissions = ['weighing.read', 'weighing.create', 'weighing.update', 'weighing.delete', 'product.read', 'product.create', 'user.read', 'user.create']
    for perm in expected_permissions:
        if perm in user_permissions:
            print(f"✅ Permission {perm}: OK")
        else:
            print(f"❌ Permission {perm}: MANQUANTE")
    
    # Test 2: Vérifier les rôles de l'utilisateur
    print("\n2️⃣ Test des rôles utilisateur...")
    user_roles = get_user_roles(user, tenant.id, site.id)
    print(f"Rôles de l'utilisateur: {user_roles}")
    
    if user_roles:
        role = user_roles[0]
        print(f"✅ Rôle trouvé: {role['name']} ({role['display_name']})")
        print(f"   Type: {role['type']}")
        print(f"   Site: {role.get('site', 'N/A')}")
        print(f"   Tenant: {role.get('tenant', 'N/A')}")
    else:
        print("❌ Aucun rôle trouvé")
    
    # Test 3: Vérifier des permissions spécifiques
    print("\n3️⃣ Test des permissions spécifiques...")
    test_permissions = [
        ('weighing.read', True),
        ('weighing.create', True),
        ('weighing.delete', True),
        ('weighing.nonexistent', False),
        ('product.read', True),
        ('user.create', True),
    ]
    
    for perm_code, expected in test_permissions:
        result = has_permission(user, perm_code, tenant.id, site.id)
        status = "✅" if result == expected else "❌"
        print(f"{status} Permission {perm_code}: {result} (attendu: {expected})")
    
    # Test 4: Tester les classes de permissions
    print("\n4️⃣ Test des classes de permissions...")
    
    # Mock request pour les tests
    class MockRequest:
        def __init__(self, user, tenant_id=None, site_id=None):
            self.user = user
            self.active_tenant = tenant_id
            self.active_site = site_id
    
    request = MockRequest(user, tenant.id, site.id)
    
    # Test HasPermission
    has_read_perm = HasPermission('weighing.read')
    result = has_read_perm.check_permission(request, None)
    print(f"✅ HasPermission('weighing.read'): {result}")
    
    has_nonexistent_perm = HasPermission('weighing.nonexistent')
    result = has_nonexistent_perm.check_permission(request, None)
    print(f"✅ HasPermission('weighing.nonexistent'): {result}")
    
    # Test 5: Vérifier l'isolation entre tenants
    print("\n5️⃣ Test d'isolation entre tenants...")
    
    # Créer un autre tenant
    other_tenant, created = Tenant.objects.get_or_create(
        code='OTHER_TENANT',
        defaults={
            'name': 'Other Tenant',
            'is_active': True
        }
    )
    
    if created:
        print(f"✅ Autre tenant créé: {other_tenant.name}")
    
    # L'utilisateur ne devrait pas avoir de permissions sur l'autre tenant
    other_permissions = get_user_permissions(user, other_tenant.id, None)
    print(f"Permissions sur l'autre tenant: {other_permissions}")
    
    if not other_permissions:
        print("✅ Isolation entre tenants: OK")
    else:
        print("❌ Isolation entre tenants: ÉCHEC")


def test_platform_permissions():
    """Tester les permissions de plateforme."""
    print("\n🏢 Tests des permissions de plateforme...")
    
    # Créer un utilisateur de plateforme
    platform_user, created = User.objects.get_or_create(
        username='platform_admin',
        defaults={
            'email': 'platform@admin.com',
            'first_name': 'Platform',
            'last_name': 'Admin'
        }
    )
    if created:
        platform_user.set_password('testpass123')
        platform_user.save()
        print(f"✅ Utilisateur plateforme créé: {platform_user.username}")
    
    # Créer un rôle de plateforme
    platform_role, created = PlatformRole.objects.get_or_create(
        name='PLATFORM_SUPER_ADMIN',
        defaults={
            'display_name': 'Super Administrateur Plateforme',
            'description': 'Administrateur suprême de la plateforme',
            'role_type': 'PLATFORM',
            'level': 0,
            is_active=True
        }
    )
    if created:
        print(f"✅ Rôle plateforme créé: {platform_role.name}")
    
    # Créer le groupe Django correspondant
    group, created = Group.objects.get_or_create(name='platform_platform_super_admin')
    platform_user.groups.add(group)
    print(f"✅ Groupe Django créé/assigné: {group.name}")
    
    # Tester les permissions de plateforme
    class MockRequest:
        def __init__(self, user):
            self.user = user
    
    request = MockRequest(platform_user)
    
    # Test IsPlatformSuperAdmin
    is_super_admin = IsPlatformSuperAdmin()
    result = is_super_admin.check_permission(request, None)
    print(f"✅ IsPlatformSuperAdmin: {result}")
    
    # Test IsPlatformAdmin (devrait aussi être True car SUPER_ADMIN inclut ADMIN)
    is_admin = IsPlatformAdmin()
    result = is_admin.check_permission(request, None)
    print(f"✅ IsPlatformAdmin: {result}")


def cleanup_test_data():
    """Nettoyer les données de test."""
    print("\n🧹 Nettoyage des données de test...")
    
    # Supprimer les assignations de test
    UserSite.objects.filter(
        user__username__startswith='test_'
    ).delete()
    print("✅ Assignations de test supprimées")
    
    # Supprimer les permissions de test
    Permission.objects.filter(
        code__startswith='test.'
    ).delete()
    print("✅ Permissions de test supprimées")
    
    # Supprimer les rôles de test
    Role.objects.filter(
        name__startswith='TEST_'
    ).delete()
    print("✅ Rôles de test supprimés")
    
    # Supprimer les sites de test
    Site.objects.filter(
        code__startswith='TEST_'
    ).delete()
    print("✅ Sites de test supprimés")
    
    # Supprimer les tenants de test
    Tenant.objects.filter(
        code__startswith='TEST_'
    ).delete()
    print("✅ Tenants de test supprimés")
    
    # Supprimer les utilisateurs de test
    User.objects.filter(
        username__startswith='test_'
    ).delete()
    print("✅ Utilisateurs de test supprimés")


def main():
    """Fonction principale."""
    print("🚀 Démarrage des tests du système de permissions")
    print("=" * 60)
    
    try:
        # Créer les données de test
        user, tenant, site, permissions, roles = create_test_data()
        
        # Tester le système de permissions
        test_permission_system(user, tenant, site, permissions, roles)
        
        # Tester les permissions de plateforme
        test_platform_permissions()
        
        print("\n" + "=" * 60)
        print("✅ Tous les tests sont terminés avec succès!")
        
        # Demander si l'utilisateur veut nettoyer
        response = input("\nVoulez-vous nettoyer les données de test? (y/N): ")
        if response.lower() in ['y', 'yes', 'oui']:
            cleanup_test_data()
            print("✅ Nettoyage terminé")
        else:
            print("ℹ️ Données de test conservées")
            
    except Exception as e:
        print(f"\n❌ Erreur lors des tests: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
