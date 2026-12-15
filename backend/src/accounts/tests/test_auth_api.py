"""
Tests for accounts authentication API.
"""
import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.fixture
def api_client():
    """Create API client."""
    return APIClient()


@pytest.fixture
def test_user():
    """Create test user."""
    return User.objects.create_user(
        username='testuser@test.com',
        email='testuser@test.com',
        password='testpass123',
        first_name='Test',
        last_name='User',
    )


@pytest.fixture
def admin_user():
    """Create admin user."""
    return User.objects.create_superuser(
        username='admin@test.com',
        email='admin@test.com',
        password='adminpass123',
        first_name='Admin',
        last_name='User',
    )


@pytest.mark.django_db
class TestAuthenticationAPI:
    """Test authentication endpoints."""

    def test_login_success(self, api_client, test_user):
        """Test successful login."""
        url = reverse('login')
        data = {
            'username': 'testuser@test.com',
            'password': 'testpass123'
        }

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_200_OK
        assert response.data['success'] is True
        assert 'access_token' in response.data['data']
        assert 'refresh_token' in response.data['data']

    def test_login_invalid_credentials(self, api_client):
        """Test login with invalid credentials."""
        url = reverse('login')
        data = {
            'username': 'invalid@test.com',
            'password': 'wrongpass'
        }

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_refresh_token(self, api_client, test_user):
        """Test token refresh."""
        login_url = reverse('login')
        login_data = {
            'username': 'testuser@test.com',
            'password': 'testpass123'
        }
        login_response = api_client.post(login_url, login_data)
        refresh_token = login_response.data['data']['refresh_token']

        refresh_url = reverse('refresh_token')
        refresh_data = {'refresh': refresh_token}

        response = api_client.post(refresh_url, refresh_data)

        assert response.status_code == status.HTTP_200_OK
        payload = response.data.get('data', response.data) if isinstance(response.data, dict) else response.data
        assert 'access' in response.data or 'access' in payload or 'access_token' in payload


@pytest.mark.django_db
class TestUserManagementAPI:
    """Test user management endpoints."""

    def test_user_list_requires_authentication(self, api_client):
        """Unauthenticated users cannot list users."""
        list_url = reverse('user-list')
        response = api_client.get(list_url)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_user_list_as_admin(self, api_client, admin_user):
        """Admin users can list users."""
        api_client.force_authenticate(user=admin_user)

        response = api_client.get(reverse('user-list'))

        assert response.status_code == status.HTTP_200_OK
