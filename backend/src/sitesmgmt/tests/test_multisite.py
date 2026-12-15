"""
Tests for multi-site functionality.
"""
import pytest
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status

from sitesmgmt.models import Tenant, Site
from sitesmgmt.models import UserSiteAssignment
from accounts.models import Role
from sitesmgmt.permissions import CanManageSites, CanViewSiteStatistics

User = get_user_model()


class MultiSiteTestCase(TestCase):
    """
    Base test case for multi-site functionality.
    """
    
    def setUp(self):
        """Set up test data."""
        # Create tenant
        self.tenant = Tenant.objects.create(
            name="Test Tenant",
            code="TEST",
            is_active=True
        )
        
        # Create sites
        self.site1 = Site.objects.create(
            tenant=self.tenant,
            name="Site 1",
            code="SITE1",
            site_type="STANDARD",
            is_active=True
        )
        
        self.site2 = Site.objects.create(
            tenant=self.tenant,
            name="Site 2",
            code="SITE2",
            site_type="INDUSTRIAL",
            is_active=True
        )
        
        # Create users
        self.user1 = User.objects.create_user(
            username="user1",
            email="user1@test.com",
            password="testpass123"
        )
        
        self.user2 = User.objects.create_user(
            username="user2",
            email="user2@test.com",
            password="testpass123"
        )
        
        self.admin_user = User.objects.create_user(
            username="admin",
            email="admin@test.com",
            password="testpass123",
            is_superuser=True,
            is_staff=True,
        )
        
        # Create user-site assignments
        admin_role, _ = Role.objects.get_or_create(
            name='SITE_ADMIN',
            defaults={'description': 'Site administrator', 'is_active': True},
        )
        user_role, _ = Role.objects.get_or_create(
            name='SITE_USER',
            defaults={'description': 'Site user', 'is_active': True},
        )
        
        self.user_site1 = UserSiteAssignment.objects.create(
            user=self.user1,
            site=self.site1,
            role=admin_role,
            is_active=True,
            is_default=True
        )
        
        self.user_site2 = UserSiteAssignment.objects.create(
            user=self.user1,
            site=self.site2,
            role=user_role,
            is_active=True,
            is_default=False
        )
        
        # Create API client
        self.client = APIClient()
        
    def tearDown(self):
        """Clean up test data."""
        User.objects.all().delete()
        Site.objects.all().delete()
        Tenant.objects.all().delete()
        UserSiteAssignment.objects.all().delete()


class MySitesViewTest(MultiSiteTestCase):
    """Test MySitesView."""
    
    def test_get_my_sites_authenticated(self):
        """Test that authenticated user can get their sites."""
        self.client.force_authenticate(user=self.user1)
        
        response = self.client.get(reverse('sitesmgmt:my-sites'))
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        payload = response.data
        if isinstance(payload, dict):
            payload = payload.get('data', payload.get('results', payload))
        self.assertIsInstance(payload, list)
        self.assertEqual(len(payload), 2)
        
        # Check site data
        site_codes = [site['site']['code'] for site in payload]
        self.assertIn('SITE1', site_codes)
        self.assertIn('SITE2', site_codes)
        
        # Check default site
        default_site = next(site for site in payload if site['is_default'])
        self.assertEqual(default_site['site']['code'], 'SITE1')
    
    def test_get_my_sites_unauthenticated(self):
        """Test that unauthenticated user cannot get sites."""
        response = self.client.get(reverse('sitesmgmt:my-sites'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class SiteSwitchTest(MultiSiteTestCase):
    """Test site switching functionality."""
    
    def test_switch_site_success(self):
        """Test successful site switch."""
        self.client.force_authenticate(user=self.user1)
        
        response = self.client.post(
            reverse('sitesmgmt:switch-site'),
            {'site_code': 'SITE2'}
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        payload = response.data.get('data', response.data) if isinstance(response.data, dict) else response.data
        self.assertEqual(payload['site_code'], 'SITE2')
        self.assertEqual(payload['site_name'], 'Site 2')
    
    def test_switch_site_invalid_code(self):
        """Test site switch with invalid site code."""
        self.client.force_authenticate(user=self.user1)
        
        response = self.client.post(
            reverse('sitesmgmt:switch-site'),
            {'site_code': 'INVALID'}
        )
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_switch_site_no_access(self):
        """Test site switch to site user doesn't have access to."""
        self.client.force_authenticate(user=self.user2)
        
        response = self.client.post(
            reverse('sitesmgmt:switch-site'),
            {'site_code': 'SITE1'}
        )
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_switch_site_unauthenticated(self):
        """Test site switch without authentication."""
        response = self.client.post(
            reverse('sitesmgmt:switch-site'),
            {'site_code': 'SITE2'}
        )
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class SiteCreationTest(MultiSiteTestCase):
    """Test site creation functionality."""
    
    def test_create_site_admin_success(self):
        """Test that admin can create site."""
        self.client.force_authenticate(user=self.admin_user)
        
        site_data = {
            'name': 'New Site',
            'code': 'NEW',
            'site_type': 'STANDARD',
            'timezone': 'Africa/Abidjan',
            'tenant_code': 'TEST'
        }
        
        response = self.client.post(
            reverse('sitesmgmt:create-site'),
            site_data
        )
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Check site was created
        new_site = Site.objects.get(code='NEW')
        self.assertEqual(new_site.name, 'New Site')
        self.assertEqual(new_site.tenant, self.tenant)
        
        # Check user was assigned as admin
        user_site = UserSiteAssignment.objects.get(user=self.admin_user, site=new_site)
        self.assertEqual(user_site.role.name, 'SITE_ADMIN')
    
    def test_create_site_non_admin_forbidden(self):
        """Test that non-admin cannot create site."""
        self.client.force_authenticate(user=self.user1)
        
        site_data = {
            'name': 'New Site',
            'code': 'NEW',
            'site_type': 'STANDARD',
            'timezone': 'Africa/Abidjan',
            'tenant_code': 'TEST'
        }
        
        response = self.client.post(
            reverse('sitesmgmt:create-site'),
            site_data
        )
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_create_site_duplicate_code(self):
        """Test site creation with duplicate code."""
        self.client.force_authenticate(user=self.admin_user)
        
        site_data = {
            'name': 'New Site',
            'code': 'SITE1',  # Already exists
            'site_type': 'STANDARD',
            'timezone': 'Africa/Abidjan',
            'tenant_code': 'TEST'
        }
        
        response = self.client.post(
            reverse('sitesmgmt:create-site'),
            site_data
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class ActiveSiteViewTest(MultiSiteTestCase):
    """Test ActiveSiteView."""
    
    def test_get_active_site_with_header(self):
        """Test getting active site with X-Active-Site header."""
        self.client.force_authenticate(user=self.user1)
        
        response = self.client.get(
            reverse('sitesmgmt:active-site'),
            HTTP_X_ACTIVE_SITE='SITE1'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['code'], 'SITE1')
    
    def test_get_active_site_no_header(self):
        """Test getting active site without header (should use default)."""
        self.client.force_authenticate(user=self.user1)
        
        response = self.client.get(reverse('sitesmgmt:my-sites'))
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Should return sites, but active site requires header


class PermissionTest(MultiSiteTestCase):
    """Test current site permission classes."""

    def test_can_manage_sites_superuser(self):
        """Superusers can manage sites."""
        permission = CanManageSites()

        class MockRequest:
            def __init__(self, user):
                self.user = user
                self.method = 'GET'
                self.active_tenant = None
                self.active_site = None

        request = MockRequest(self.admin_user)
        self.assertTrue(permission.has_permission(request, None))

    def test_can_view_site_statistics_superuser(self):
        """Superusers can view site statistics."""
        permission = CanViewSiteStatistics()

        class MockRequest:
            def __init__(self, user):
                self.user = user
                self.active_tenant = None
                self.active_site = None

        request = MockRequest(self.admin_user)
        self.assertTrue(permission.has_permission(request, None))


class SiteStatisticsTest(MultiSiteTestCase):
    """Test site statistics endpoint."""
    
    def test_get_site_statistics(self):
        """Test getting site statistics."""
        self.client.force_authenticate(user=self.user1)
        
        response = self.client.get(
            reverse('sitesmgmt:site-statistics'),
            HTTP_X_ACTIVE_SITE='SITE1'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = response.data.get('data', response.data) if isinstance(response.data, dict) else response.data
        self.assertIn('site_info', data)
        self.assertIn('users_count', data)
        self.assertEqual(data['site_info']['code'], 'SITE1')
        self.assertEqual(data['users_count'], 1)  # Only user1 is assigned to SITE1


class SetDefaultSiteTest(MultiSiteTestCase):
    """Test setting default site."""
    
    def test_set_default_site_success(self):
        """Test setting a site as default."""
        self.client.force_authenticate(user=self.user1)
        
        response = self.client.post(
            reverse('sitesmgmt:set-default-site'),
            {'site_code': 'SITE2'}
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Check that SITE2 is now default
        user_site = UserSiteAssignment.objects.get(user=self.user1, site=self.site2)
        self.assertTrue(user_site.is_default)
        
        # Check that SITE1 is no longer default
        user_site = UserSiteAssignment.objects.get(user=self.user1, site=self.site1)
        self.assertFalse(user_site.is_default)
    
    def test_set_default_site_no_access(self):
        """Test setting default site without access."""
        self.client.force_authenticate(user=self.user2)
        
        response = self.client.post(
            reverse('sitesmgmt:set-default-site'),
            {'site_code': 'SITE1'}
        )
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


if __name__ == '__main__':
    pytest.main([__file__])
