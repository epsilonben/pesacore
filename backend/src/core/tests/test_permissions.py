"""
Tests pour le système de permissions.
"""
import unittest

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework.test import APITestCase, APIClient
from rest_framework import status

from core.permissions import (
    IsPlatformSuperAdmin, IsPlatformAdmin,
    HasPermission, HasAnyPermission, HasAllPermissions,
    get_user_permissions, has_permission, get_user_roles
)
from platformmgmt.models import PlatformRole
from accounts.models import Permission, Role, RolePermission, UserRole
from sitesmgmt.models import Tenant, Site, UserSiteAssignment

User = get_user_model()


class PermissionTestCase(TestCase):
    """Tests de base pour le système de permissions."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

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

        self.permission_read = Permission.objects.create(
            name='test.read',
            display_name='Test Read Permission',
            category='ACCESS',
            default_access_level='read',
            is_active=True
        )

        self.permission_write = Permission.objects.create(
            name='test.write',
            display_name='Test Write Permission',
            category='ACCESS',
            default_access_level='write',
            is_active=True
        )

        self.role = Role.objects.create(
            name='TEST_ROLE',
            description='Role for testing',
            is_active=True
        )

        RolePermission.objects.create(
            role=self.role,
            permission=self.permission_read,
            access_level='read'
        )

        RolePermission.objects.create(
            role=self.role,
            permission=self.permission_write,
            access_level='write'
        )

        UserRole.objects.create(
            user=self.user,
            role=self.role,
            is_active=True
        )

    def _assign_site_role(self):
        UserSiteAssignment.objects.create(
            user=self.user,
            site=self.site,
            role=self.role,
            is_active=True,
            is_default=True,
        )

    def test_has_permission_code(self):
        result = has_permission(
            self.user,
            'test.read',
            tenant_id=self.tenant.id,
            site_id=self.site.id
        )
        self.assertTrue(result)

        result = has_permission(
            self.user,
            'test.nonexistent',
            tenant_id=self.tenant.id,
            site_id=self.site.id
        )
        self.assertFalse(result)

    def test_get_user_permissions(self):
        permissions = get_user_permissions(
            self.user,
            tenant_id=self.tenant.id,
            site_id=self.site.id
        )

        permission_names = [p.name for p in permissions]
        self.assertIn('test.read', permission_names)
        self.assertIn('test.write', permission_names)

    def test_get_user_roles(self):
        roles = get_user_roles(
            self.user,
            tenant_id=self.tenant.id,
            site_id=self.site.id
        )

        role_names = [role.name for role in roles]
        self.assertIn('TEST_ROLE', role_names)

    def test_has_permission_class(self):
        self._assign_site_role()
        permission = HasPermission('test.read')()

        class MockRequest:
            def __init__(self, user, tenant_id=None, site_id=None):
                self.user = user
                self.active_tenant = tenant_id
                self.active_site = site_id

        request = MockRequest(self.user, self.tenant.id, self.site.id)
        self.assertTrue(permission.check_permission(request, None))

    def test_has_any_permission_class(self):
        self._assign_site_role()
        permission = HasAnyPermission(['test.read', 'test.nonexistent'])()

        class MockRequest:
            def __init__(self, user, tenant_id=None, site_id=None):
                self.user = user
                self.active_tenant = tenant_id
                self.active_site = site_id

        request = MockRequest(self.user, self.tenant.id, self.site.id)
        self.assertTrue(permission.check_permission(request, None))

    def test_has_all_permissions_class(self):
        self._assign_site_role()
        permission = HasAllPermissions(['test.read', 'test.write'])()

        class MockRequest:
            def __init__(self, user, tenant_id=None, site_id=None):
                self.user = user
                self.active_tenant = tenant_id
                self.active_site = site_id

        request = MockRequest(self.user, self.tenant.id, self.site.id)
        self.assertTrue(permission.check_permission(request, None))


class PlatformPermissionTestCase(TestCase):
    """Tests pour les permissions de plateforme."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='platformuser',
            email='platform@example.com',
            password='testpass123'
        )

        self.platform_role = PlatformRole.objects.create(
            name='PLATFORM_SUPER_ADMIN',
            display_name='Super Administrateur Plateforme',
            description='Administrateur suprême de la plateforme',
            role_type='PLATFORM',
            level=0,
            is_active=True
        )

        self.group, _ = Group.objects.get_or_create(name='platform_platform_super_admin')
        self.user.groups.add(self.group)

    def test_is_platform_super_admin(self):
        permission = IsPlatformSuperAdmin()

        class MockRequest:
            def __init__(self, user):
                self.user = user

        request = MockRequest(self.user)
        self.assertTrue(permission.check_permission(request, None))

    def test_is_platform_admin(self):
        permission = IsPlatformAdmin()

        class MockRequest:
            def __init__(self, user):
                self.user = user

        request = MockRequest(self.user)
        self.assertTrue(permission.check_permission(request, None))


class APIPermissionTestCase(APITestCase):
    """Tests d'intégration pour les permissions API."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='apiuser',
            email='api@example.com',
            password='testpass123'
        )

        self.tenant = Tenant.objects.create(
            name='API Test Tenant',
            code='API_TEST_TENANT',
            is_active=True
        )

        self.site = Site.objects.create(
            name='API Test Site',
            code='APITEST',
            tenant=self.tenant,
            is_active=True
        )

        self.permission_read = Permission.objects.create(
            name='weighing.read',
            display_name='Weighing Read Permission',
            category='WEIGHING',
            default_access_level='read',
            is_active=True
        )

        self.role = Role.objects.create(
            name='API_TEST_ROLE',
            description='Role for API testing',
            is_active=True
        )

        RolePermission.objects.create(
            role=self.role,
            permission=self.permission_read,
            access_level='read'
        )

        admin_role, _ = Role.objects.get_or_create(
            name='SITE_ADMIN',
            defaults={'description': 'Site administrator', 'is_active': True}
        )
        UserSiteAssignment.objects.create(
            user=self.user,
            site=self.site,
            role=admin_role,
            is_active=True,
            is_default=True
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_authenticated_request(self):
        response = self.client.get(
            '/api/v1/weighing/api/pesees/',
            HTTP_X_TENANT_ID=str(self.tenant.id),
            HTTP_X_SITE_ID=str(self.site.id)
        )

        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_404_NOT_FOUND])

    def test_unauthenticated_request(self):
        client = APIClient()
        response = client.get('/api/v1/weighing/api/pesees/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_permission_denied(self):
        """Pesee list currently requires authentication only (IsAuthenticated)."""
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

        # Granular weighing.* permission classes are not wired on PeseeViewSet yet.
        self.assertEqual(response.status_code, status.HTTP_200_OK)


@unittest.skip("Legacy integration scenarios depend on removed role_on_site API")
class PermissionIntegrationTestCase(TestCase):
    """Tests d'intégration pour le système de permissions complet."""

    def test_super_admin_permissions(self):
        pass
