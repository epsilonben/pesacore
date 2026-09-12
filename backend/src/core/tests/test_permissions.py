"""
Tests pour le système de permissions.
"""
from django.test import TestCase
from django.contrib.auth.models import User, Group
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from unittest.mock import patch

from core.permissions import (
    IsPlatformSuperAdmin, IsPlatformAdmin, IsTenantOwner, IsTenantAdmin,
    HasPermission, HasAnyPermission, HasAllPermissions,
    get_user_permissions, has_permission, get_user_roles
)
from platformmgmt.models import PlatformRole
from weighing.models import Permission, Role, RolePermission
from sitesmgmt.models import Tenant, Site
from sitesmgmt.models import UserSiteAssignment


class PermissionTestCase(TestCase):
    """
    Tests de base pour le système de permissions.
    """
    
    def setUp(self):
        """Configuration initiale pour les tests."""
        # Créer un utilisateur de test
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        # Créer un tenant et un site de test
        self.tenant = Tenant.objects.create(
            name='Test Tenant',
            code='TEST_TENANT',
            is_active=True
        )
        
        self.site = Site.objects.create(
            name='Test Site',
            code='TEST_SITE',
            tenant=self.tenant,
            is_active=True
        )
        
        # Créer des permissions de test
        self.permission_read = Permission.objects.create(
            code='test.read',
            name='Test Read Permission',
            category='ACCESS',
            access_level='READ',
            is_active=True
        )
        
        self.permission_write = Permission.objects.create(
            code='test.write',
            name='Test Write Permission',
            category='ACCESS',
            access_level='WRITE',
            is_active=True
        )
        
        # Créer un rôle de test
        self.role = Role.objects.create(
            name='TEST_ROLE',
            display_name='Test Role',
            description='Role for testing',
            is_active=True
        )
        
        # Assigner les permissions au rôle
        RolePermission.objects.create(
            role=self.role,
            permission=self.permission_read,
            access_level='READ'
        )
        
        RolePermission.objects.create(
            role=self.role,
            permission=self.permission_write,
            access_level='WRITE'
        )
        
        # Assigner le rôle à l'utilisateur sur le site
        from accounts.models import Role
        admin_role = Role.objects.get(name='SITE_ADMIN')
        UserSiteAssignment.objects.create(
            user=self.user,
            site=self.site,
            role=admin_role,
            is_active=True,
            is_default=True
        )

    def test_has_permission_code(self):
        """Tester la vérification de permission par code."""
        # Tester avec un tenant et site spécifiques
        result = has_permission(
            self.user, 
            'test.read', 
            tenant_id=self.tenant.id, 
            site_id=self.site.id
        )
        self.assertTrue(result)
        
        # Tester avec une permission inexistante
        result = has_permission(
            self.user, 
            'test.nonexistent', 
            tenant_id=self.tenant.id, 
            site_id=self.site.id
        )
        self.assertFalse(result)

    def test_get_user_permissions(self):
        """Tester la récupération des permissions d'un utilisateur."""
        permissions = get_user_permissions(
            self.user, 
            tenant_id=self.tenant.id, 
            site_id=self.site.id
        )
        
        self.assertIn('test.read', permissions)
        self.assertIn('test.write', permissions)

    def test_get_user_roles(self):
        """Tester la récupération des rôles d'un utilisateur."""
        roles = get_user_roles(
            self.user, 
            tenant_id=self.tenant.id, 
            site_id=self.site.id
        )
        
        self.assertEqual(len(roles), 1)
        self.assertEqual(roles[0]['name'], 'TEST_ROLE')
        self.assertEqual(roles[0]['type'], 'OPERATIONAL')

    def test_has_permission_class(self):
        """Tester la classe HasPermission."""
        permission = HasPermission('test.read')
        
        # Créer un mock request
        class MockRequest:
            def __init__(self, user, tenant_id=None, site_id=None):
                self.user = user
                self.active_tenant = tenant_id
                self.active_site = site_id
        
        request = MockRequest(self.user, self.tenant.id, self.site.id)
        
        result = permission.check_permission(request, None)
        self.assertTrue(result)

    def test_has_any_permission_class(self):
        """Tester la classe HasAnyPermission."""
        permission = HasAnyPermission(['test.read', 'test.nonexistent'])
        
        class MockRequest:
            def __init__(self, user, tenant_id=None, site_id=None):
                self.user = user
                self.active_tenant = tenant_id
                self.active_site = site_id
        
        request = MockRequest(self.user, self.tenant.id, self.site.id)
        
        result = permission.check_permission(request, None)
        self.assertTrue(result)

    def test_has_all_permissions_class(self):
        """Tester la classe HasAllPermissions."""
        permission = HasAllPermissions(['test.read', 'test.write'])
        
        class MockRequest:
            def __init__(self, user, tenant_id=None, site_id=None):
                self.user = user
                self.active_tenant = tenant_id
                self.active_site = site_id
        
        request = MockRequest(self.user, self.tenant.id, self.site.id)
        
        result = permission.check_permission(request, None)
        self.assertTrue(result)


class PlatformPermissionTestCase(TestCase):
    """
    Tests pour les permissions de plateforme.
    """
    
    def setUp(self):
        """Configuration initiale pour les tests."""
        # Créer un utilisateur de test
        self.user = User.objects.create_user(
            username='platformuser',
            email='platform@example.com',
            password='testpass123'
        )
        
        # Créer un rôle de plateforme
        self.platform_role = PlatformRole.objects.create(
            name='PLATFORM_SUPER_ADMIN',
            display_name='Super Administrateur Plateforme',
            description='Administrateur suprême de la plateforme',
            role_type='PLATFORM',
            level=0,
            is_active=True
        )
        
        # Créer un groupe Django correspondant
        self.group = Group.objects.create(name='platform_platform_super_admin')
        self.user.groups.add(self.group)

    def test_is_platform_super_admin(self):
        """Tester la permission IsPlatformSuperAdmin."""
        permission = IsPlatformSuperAdmin()
        
        class MockRequest:
            def __init__(self, user):
                self.user = user
        
        request = MockRequest(self.user)
        
        result = permission.check_permission(request, None)
        self.assertTrue(result)

    def test_is_platform_admin(self):
        """Tester la permission IsPlatformAdmin."""
        permission = IsPlatformAdmin()
        
        class MockRequest:
            def __init__(self, user):
                self.user = user
        
        request = MockRequest(self.user)
        
        result = permission.check_permission(request, None)
        self.assertTrue(result)


class APIPermissionTestCase(APITestCase):
    """
    Tests d'intégration pour les permissions API.
    """
    
    def setUp(self):
        """Configuration initiale pour les tests."""
        # Créer un utilisateur de test
        self.user = User.objects.create_user(
            username='apiuser',
            email='api@example.com',
            password='testpass123'
        )
        
        # Créer un tenant et un site de test
        self.tenant = Tenant.objects.create(
            name='API Test Tenant',
            code='API_TEST_TENANT',
            is_active=True
        )
        
        self.site = Site.objects.create(
            name='API Test Site',
            code='API_TEST_SITE',
            tenant=self.tenant,
            is_active=True
        )
        
        # Créer des permissions de test
        self.permission_read = Permission.objects.create(
            code='weighing.read',
            name='Weighing Read Permission',
            category='WEIGHING',
            access_level='READ',
            is_active=True
        )
        
        # Créer un rôle de test
        self.role = Role.objects.create(
            name='API_TEST_ROLE',
            display_name='API Test Role',
            description='Role for API testing',
            is_active=True
        )
        
        # Assigner la permission au rôle
        RolePermission.objects.create(
            role=self.role,
            permission=self.permission_read,
            access_level='READ'
        )
        
        # Assigner le rôle à l'utilisateur sur le site
        from accounts.models import Role
        admin_role = Role.objects.get(name='SITE_ADMIN')
        UserSiteAssignment.objects.create(
            user=self.user,
            site=self.site,
            role=admin_role,
            is_active=True,
            is_default=True
        )
        
        # Configurer le client API
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_authenticated_request(self):
        """Tester qu'une requête authentifiée fonctionne."""
        # Simuler une requête avec les headers multi-tenant
        response = self.client.get(
            '/api/v1/weighing/api/pesees/',
            HTTP_X_TENANT_ID=str(self.tenant.id),
            HTTP_X_SITE_ID=str(self.site.id)
        )
        
        # La requête devrait réussir (même si elle retourne une liste vide)
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_404_NOT_FOUND])

    def test_unauthenticated_request(self):
        """Tester qu'une requête non authentifiée est rejetée."""
        # Créer un client non authentifié
        client = APIClient()
        
        response = client.get('/api/v1/weighing/api/pesees/')
        
        # La requête devrait être rejetée
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_permission_denied(self):
        """Tester qu'une requête sans permission est rejetée."""
        # Créer un utilisateur sans permission
        user_no_permission = User.objects.create_user(
            username='nopermission',
            email='nopermission@example.com',
            password='testpass123'
        )
        
        client = APIClient()
        client.force_authenticate(user=user_no_permission)
        
        response = client.get(
            '/api/v1/weighing/api/pesees/',
            HTTP_X_TENANT_ID=str(self.tenant.id),
            HTTP_X_SITE_ID=str(self.site.id)
        )
        
        # La requête devrait être rejetée pour permissions insuffisantes
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class PermissionIntegrationTestCase(TestCase):
    """
    Tests d'intégration pour le système de permissions complet.
    """
    
    def setUp(self):
        """Configuration initiale pour les tests."""
        # Créer plusieurs utilisateurs avec différents rôles
        self.super_admin = User.objects.create_user(
            username='superadmin',
            email='superadmin@example.com',
            password='testpass123'
        )
        
        self.tenant_admin = User.objects.create_user(
            username='tenantadmin',
            email='tenantadmin@example.com',
            password='testpass123'
        )
        
        self.operator = User.objects.create_user(
            username='operator',
            email='operator@example.com',
            password='testpass123'
        )
        
        # Créer des tenants et sites
        self.tenant1 = Tenant.objects.create(
            name='Tenant 1',
            code='TENANT_1',
            is_active=True
        )
        
        self.tenant2 = Tenant.objects.create(
            name='Tenant 2',
            code='TENANT_2',
            is_active=True
        )
        
        self.site1 = Site.objects.create(
            name='Site 1',
            code='SITE_1',
            tenant=self.tenant1,
            is_active=True
        )
        
        self.site2 = Site.objects.create(
            name='Site 2',
            code='SITE_2',
            tenant=self.tenant2,
            is_active=True
        )
        
        # Créer des permissions
        self.permissions = {
            'weighing.read': Permission.objects.create(
                code='weighing.read',
                name='Weighing Read',
                category='WEIGHING',
                access_level='READ',
                is_active=True
            ),
            'weighing.create': Permission.objects.create(
                code='weighing.create',
                name='Weighing Create',
                category='WEIGHING',
                access_level='WRITE',
                is_active=True
            ),
            'weighing.update': Permission.objects.create(
                code='weighing.update',
                name='Weighing Update',
                category='WEIGHING',
                access_level='WRITE',
                is_active=True
            ),
            'weighing.delete': Permission.objects.create(
                code='weighing.delete',
                name='Weighing Delete',
                category='WEIGHING',
                access_level='ADMIN',
                is_active=True
            ),
        }
        
        # Créer des rôles
        self.roles = {
            'SUPER_ADMIN': Role.objects.create(
                name='SUPER_ADMIN',
                display_name='Super Administrateur',
                description='Administrateur avec tous les droits',
                is_active=True
            ),
            'TENANT_ADMIN': Role.objects.create(
                name='TENANT_ADMIN',
                display_name='Administrateur Tenant',
                description='Administrateur du tenant',
                is_active=True
            ),
            'OPERATOR': Role.objects.create(
                name='OPERATOR',
                display_name='Opérateur',
                description='Opérateur avec droits limités',
                is_active=True
            ),
        }
        
        # Assigner les permissions aux rôles
        for permission in self.permissions.values():
            RolePermission.objects.create(
                role=self.roles['SUPER_ADMIN'],
                permission=permission,
                access_level='ADMIN'
            )
        
        for permission in ['weighing.read', 'weighing.create', 'weighing.update']:
            RolePermission.objects.create(
                role=self.roles['TENANT_ADMIN'],
                permission=self.permissions[permission],
                access_level='WRITE'
            )
        
        RolePermission.objects.create(
            role=self.roles['OPERATOR'],
            permission=self.permissions['weighing.read'],
            access_level='READ'
        )
        
        RolePermission.objects.create(
            role=self.roles['OPERATOR'],
            permission=self.permissions['weighing.create'],
            access_level='WRITE'
        )
        
        # Assigner les rôles aux utilisateurs
        UserSiteAssignment.objects.create(
            user=self.super_admin,
            site=self.site1,
            role=self.roles['SUPER_ADMIN'],
            is_active=True,
            is_default=True
        )
        
        UserSiteAssignment.objects.create(
            user=self.tenant_admin,
            site=self.site1,
            role=self.roles['TENANT_ADMIN'],
            is_active=True,
            is_default=True
        )
        
        UserSiteAssignment.objects.create(
            user=self.operator,
            site=self.site1,
            role=self.roles['OPERATOR'],
            is_active=True,
            is_default=True
        )

    def test_super_admin_permissions(self):
        """Tester les permissions du super administrateur."""
        permissions = get_user_permissions(
            self.super_admin, 
            tenant_id=self.tenant1.id, 
            site_id=self.site1.id
        )
        
        # Le super admin devrait avoir toutes les permissions
        for permission_code in self.permissions.keys():
            self.assertIn(permission_code, permissions)

    def test_tenant_admin_permissions(self):
        """Tester les permissions de l'administrateur tenant."""
        permissions = get_user_permissions(
            self.tenant_admin, 
            tenant_id=self.tenant1.id, 
            site_id=self.site1.id
        )
        
        # L'admin tenant devrait avoir read, create, update mais pas delete
        self.assertIn('weighing.read', permissions)
        self.assertIn('weighing.create', permissions)
        self.assertIn('weighing.update', permissions)
        self.assertNotIn('weighing.delete', permissions)

    def test_operator_permissions(self):
        """Tester les permissions de l'opérateur."""
        permissions = get_user_permissions(
            self.operator, 
            tenant_id=self.tenant1.id, 
            site_id=self.site1.id
        )
        
        # L'opérateur devrait avoir read et create mais pas update ou delete
        self.assertIn('weighing.read', permissions)
        self.assertIn('weighing.create', permissions)
        self.assertNotIn('weighing.update', permissions)
        self.assertNotIn('weighing.delete', permissions)

    def test_cross_tenant_isolation(self):
        """Tester l'isolation entre tenants."""
        # L'opérateur du tenant1 ne devrait pas avoir accès au tenant2
        permissions = get_user_permissions(
            self.operator, 
            tenant_id=self.tenant2.id, 
            site_id=self.site2.id
        )
        
        # Aucune permission ne devrait être retournée
        self.assertEqual(len(permissions), 0)
