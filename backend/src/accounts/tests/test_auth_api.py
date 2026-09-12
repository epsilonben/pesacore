"""
Tests for accounts authentication API.
"""
import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from sitesmgmt.models import Site

User = get_user_model()


@pytest.fixture
def api_client():
    """Create API client."""
    return APIClient()


@pytest.fixture
def test_site():
    """Create test site."""
    return Site.objects.create(
        name='Test Site',
        code='TEST',
        timezone='Africa/Abidjan'
    )


@pytest.fixture
def test_user(test_site):
    """Create test user."""
    return User.objects.create_user(
        username='testuser@test.com',
        email='testuser@test.com',
        password='testpass123',
        full_name='Test User',
        default_site=test_site
    )


@pytest.fixture
def admin_user(test_site):
    """Create admin user."""
    return User.objects.create_superuser(
        username='admin@test.com',
        email='admin@test.com',
        password='adminpass123',
        full_name='Admin User',
        default_site=test_site
    )


@pytest.mark.django_db
class TestAuthenticationAPI:
    """Test authentication endpoints."""
    
    def test_login_success(self, api_client, test_user):
        """Test successful login."""
        url = reverse('accounts:login')
        data = {
            'username': 'testuser@test.com',
            'password': 'testpass123'
        }
        
        response = api_client.post(url, data)
        
        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
        assert 'refresh' in response.data
        assert 'user' in response.data
    
    def test_login_invalid_credentials(self, api_client):
        """Test login with invalid credentials."""
        url = reverse('accounts:login')
        data = {
            'username': 'invalid@test.com',
            'password': 'wrongpass'
        }
        
        response = api_client.post(url, data)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_refresh_token(self, api_client, test_user):
        """Test token refresh."""
        # First login to get tokens
        login_url = reverse('accounts:login')
        login_data = {
            'username': 'testuser@test.com',
            'password': 'testpass123'
        }
        login_response = api_client.post(login_url, login_data)
        refresh_token = login_response.data['refresh']
        
        # Test refresh
        refresh_url = reverse('accounts:refresh')
        refresh_data = {'refresh': refresh_token}
        
        response = api_client.post(refresh_url, refresh_data)
        
        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
    
    def test_logout(self, api_client, test_user):
        """Test logout."""
        # First login to get tokens
        login_url = reverse('accounts:login')
        login_data = {
            'username': 'testuser@test.com',
            'password': 'testpass123'
        }
        login_response = api_client.post(login_url, login_data)
        refresh_token = login_response.data['refresh']
        
        # Test logout
        logout_url = reverse('accounts:logout')
        logout_data = {'refresh': refresh_token}
        
        response = api_client.post(logout_url, logout_data)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['success'] is True
    
    def test_change_password(self, api_client, test_user):
        """Test password change."""
        # Login first
        login_url = reverse('accounts:login')
        login_data = {
            'username': 'testuser@test.com',
            'password': 'testpass123'
        }
        api_client.post(login_url, login_data)
        
        # Change password
        change_url = reverse('accounts:change-password')
        change_data = {
            'old_password': 'testpass123',
            'new_password': 'newpass123',
            'new_password2': 'newpass123'
        }
        
        response = api_client.post(change_url, change_data)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['success'] is True
        
        # Verify new password works
        new_login_data = {
            'username': 'testuser@test.com',
            'password': 'newpass123'
        }
        new_login_response = api_client.post(login_url, new_login_data)
        assert new_login_response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
class TestUserManagementAPI:
    """Test user management endpoints."""
    
    def test_create_user_admin_only(self, api_client, test_user):
        """Test that only admins can create users."""
        # Login as regular user
        login_url = reverse('accounts:login')
        login_data = {
            'username': 'testuser@test.com',
            'password': 'testpass123'
        }
        api_client.post(login_url, login_data)
        
        # Try to create user
        create_url = reverse('accounts:user-create')
        create_data = {
            'username': 'newuser@test.com',
            'email': 'newuser@test.com',
            'password': 'newpass123',
            'password2': 'newpass123',
            'full_name': 'New User'
        }
        
        response = api_client.post(create_url, create_data)
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_create_user_as_admin(self, api_client, admin_user):
        """Test user creation by admin."""
        # Login as admin
        login_url = reverse('accounts:login')
        login_data = {
            'username': 'admin@test.com',
            'password': 'adminpass123'
        }
        api_client.post(login_url, login_data)
        
        # Create user
        create_url = reverse('accounts:user-create')
        create_data = {
            'username': 'newuser@test.com',
            'email': 'newuser@test.com',
            'password': 'newpass123',
            'password2': 'newpass123',
            'full_name': 'New User'
        }
        
        response = api_client.post(create_url, create_data)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['success'] is True
        assert User.objects.filter(username='newuser@test.com').exists()
    
    def test_user_list_admin_only(self, api_client, test_user):
        """Test that only admins can list users."""
        # Login as regular user
        login_url = reverse('accounts:login')
        login_data = {
            'username': 'testuser@test.com',
            'password': 'testpass123'
        }
        api_client.post(login_url, login_data)
        
        # Try to list users
        list_url = reverse('accounts:user-list')
        response = api_client.get(list_url)
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
