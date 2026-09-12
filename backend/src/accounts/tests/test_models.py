"""
Tests for accounts models.
"""
import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from sitesmgmt.models import Site, Tenant
from accounts.models import UserSession

User = get_user_model()


def _create_test_site(code='TEST'):
    tenant = Tenant.objects.create(name='Test Tenant', code=f'TEN_{code}')
    return Site.objects.create(
        name='Test Site',
        code=code,
        tenant=tenant,
        timezone='Africa/Abidjan',
    )


@pytest.mark.django_db
class TestUserModel:
    """Test User model."""

    def test_create_user(self):
        """Test user creation."""
        user = User.objects.create_user(
            username='testuser@test.com',
            email='testuser@test.com',
            password='testpass123',
            first_name='Test',
            last_name='User',
        )

        assert user.username == 'testuser@test.com'
        assert user.email == 'testuser@test.com'
        assert user.get_full_name() == 'Test User'
        assert user.is_active is True
        assert user.check_password('testpass123')

    def test_create_superuser(self):
        """Test superuser creation."""
        user = User.objects.create_superuser(
            username='admin@test.com',
            email='admin@test.com',
            password='adminpass123',
            first_name='Admin',
            last_name='User',
        )

        assert user.is_superuser is True
        assert user.is_staff is True
        assert user.is_active is True

    def test_get_full_name(self):
        """Test get_full_name method."""
        user = User.objects.create_user(
            username='testuser@test.com',
            email='testuser@test.com',
            password='testpass123',
        )

        user.first_name = 'Test'
        user.last_name = 'User'
        assert user.get_full_name() == 'Test User'

        user.first_name = ''
        user.last_name = ''
        assert user.get_full_name() == ''

    def test_get_short_name(self):
        """Test get_short_name method."""
        user = User.objects.create_user(
            username='testuser@test.com',
            email='testuser@test.com',
            password='testpass123',
        )

        user.first_name = 'Test'
        assert user.get_short_name() == 'Test'

        user.first_name = ''
        assert user.get_short_name() == ''

    def test_phone_field(self):
        """Test optional phone field storage."""
        user = User.objects.create_user(
            username='testuser@test.com',
            email='testuser@test.com',
            password='testpass123',
            phone='+22501234567',
        )

        assert user.phone == '+22501234567'


@pytest.mark.django_db
class TestUserSessionModel:
    """Test UserSession model."""

    def test_create_user_session(self):
        """Test user session creation."""
        site = _create_test_site('SESS1')
        user = User.objects.create_user(
            username='testuser@test.com',
            email='testuser@test.com',
            password='testpass123',
        )

        session = UserSession.objects.create(
            user=user,
            session_key='test-session-key-123',
            ip_address='127.0.0.1',
            expires_at=timezone.now() + timedelta(days=7),
        )

        assert session.user == user
        assert session.session_key == 'test-session-key-123'
        assert session.is_active is True

    def test_is_expired(self):
        """Test is_expired method."""
        user = User.objects.create_user(
            username='testuser@test.com',
            email='testuser@test.com',
            password='testpass123',
        )

        active_session = UserSession.objects.create(
            user=user,
            session_key='active-session-key',
            ip_address='127.0.0.1',
            expires_at=timezone.now() + timedelta(days=7),
        )
        assert active_session.is_expired() is False

        expired_session = UserSession.objects.create(
            user=user,
            session_key='expired-session-key',
            ip_address='127.0.0.1',
            expires_at=timezone.now() - timedelta(days=1),
        )
        assert expired_session.is_expired() is True

    def test_update_activity(self):
        """Test update_activity method."""
        user = User.objects.create_user(
            username='testuser@test.com',
            email='testuser@test.com',
            password='testpass123',
        )

        session = UserSession.objects.create(
            user=user,
            session_key='activity-session-key',
            ip_address='127.0.0.1',
            expires_at=timezone.now() + timedelta(days=7),
        )
        previous_activity = session.last_activity

        session.update_activity()
        session.refresh_from_db()

        assert session.last_activity >= previous_activity
