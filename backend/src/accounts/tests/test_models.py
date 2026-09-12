"""
Tests for accounts models.
"""
import pytest
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from sitesmgmt.models import Site
from accounts.models import SessionToken
from django.utils import timezone
from datetime import timedelta

User = get_user_model()


@pytest.mark.django_db
class TestUserModel:
    """Test User model."""
    
    def test_create_user(self):
        """Test user creation."""
        site = Site.objects.create(
            name='Test Site',
            code='TEST',
            timezone='Africa/Abidjan'
        )
        
        user = User.objects.create_user(
            username='testuser@test.com',
            email='testuser@test.com',
            password='testpass123',
            full_name='Test User',
            default_site=site
        )
        
        assert user.username == 'testuser@test.com'
        assert user.email == 'testuser@test.com'
        assert user.full_name == 'Test User'
        assert user.default_site == site
        assert user.is_active is True
        assert user.check_password('testpass123')
    
    def test_create_superuser(self):
        """Test superuser creation."""
        site = Site.objects.create(
            name='Test Site',
            code='TEST',
            timezone='Africa/Abidjan'
        )
        
        user = User.objects.create_superuser(
            username='admin@test.com',
            email='admin@test.com',
            password='adminpass123',
            full_name='Admin User',
            default_site=site
        )
        
        assert user.is_superuser is True
        assert user.is_staff is True
        assert user.is_active is True
    
    def test_get_full_name(self):
        """Test get_full_name method."""
        user = User.objects.create_user(
            username='testuser@test.com',
            email='testuser@test.com',
            password='testpass123'
        )
        
        # Test with full_name set
        user.full_name = 'Test User'
        assert user.get_full_name() == 'Test User'
        
        # Test with first_name and last_name
        user.full_name = ''
        user.first_name = 'Test'
        user.last_name = 'User'
        assert user.get_full_name() == 'Test User'
        
        # Test fallback to username
        user.first_name = ''
        user.last_name = ''
        assert user.get_full_name() == 'testuser@test.com'
    
    def test_get_short_name(self):
        """Test get_short_name method."""
        user = User.objects.create_user(
            username='testuser@test.com',
            email='testuser@test.com',
            password='testpass123'
        )
        
        # Test with first_name set
        user.first_name = 'Test'
        assert user.get_short_name() == 'Test'
        
        # Test fallback to username
        user.first_name = ''
        assert user.get_short_name() == 'testuser@test.com'
    
    def test_phone_validation(self):
        """Test phone number validation."""
        site = Site.objects.create(
            name='Test Site',
            code='TEST',
            timezone='Africa/Abidjan'
        )
        
        # Valid phone numbers
        valid_phones = [
            '+22501234567',
            '22501234567',
            '01234567'
        ]
        
        for phone in valid_phones:
            user = User.objects.create_user(
                username=f'test{phone}@test.com',
                email=f'test{phone}@test.com',
                password='testpass123',
                phone=phone,
                default_site=site
            )
            assert user.phone == phone.replace('+', '').replace('225', '') if phone.startswith(('+225', '225')) else phone
        
        # Invalid phone numbers
        invalid_phones = [
            '123',
            'abcdefgh',
            '+1234567890',
            '012345678901234567890'
        ]
        
        for phone in invalid_phones:
            with pytest.raises(ValidationError):
                User.objects.create_user(
                    username=f'test{phone}@test.com',
                    email=f'test{phone}@test.com',
                    password='testpass123',
                    phone=phone,
                    default_site=site
                )


@pytest.mark.django_db
class TestSessionTokenModel:
    """Test SessionToken model."""
    
    def test_create_session_token(self):
        """Test session token creation."""
        site = Site.objects.create(
            name='Test Site',
            code='TEST',
            timezone='Africa/Abidjan'
        )
        
        user = User.objects.create_user(
            username='testuser@test.com',
            email='testuser@test.com',
            password='testpass123',
            default_site=site
        )
        
        token = SessionToken.objects.create(
            user=user,
            token_id='test-token-id-123',
            expires_at=timezone.now() + timedelta(days=7)
        )
        
        assert token.user == user
        assert token.token_id == 'test-token-id-123'
        assert token.is_active is True
        assert token.retry_count == 0
    
    def test_is_expired(self):
        """Test is_expired method."""
        site = Site.objects.create(
            name='Test Site',
            code='TEST',
            timezone='Africa/Abidjan'
        )
        
        user = User.objects.create_user(
            username='testuser@test.com',
            email='testuser@test.com',
            password='testpass123',
            default_site=site
        )
        
        # Not expired token
        token = SessionToken.objects.create(
            user=user,
            token_id='test-token-id-123',
            expires_at=timezone.now() + timedelta(days=7)
        )
        assert token.is_expired() is False
        
        # Expired token
        expired_token = SessionToken.objects.create(
            user=user,
            token_id='expired-token-id-123',
            expires_at=timezone.now() - timedelta(days=1)
        )
        assert expired_token.is_expired() is True
    
    def test_mark_as_sent(self):
        """Test mark_as_sent method."""
        site = Site.objects.create(
            name='Test Site',
            code='TEST',
            timezone='Africa/Abidjan'
        )
        
        user = User.objects.create_user(
            username='testuser@test.com',
            email='testuser@test.com',
            password='testpass123',
            default_site=site
        )
        
        token = SessionToken.objects.create(
            user=user,
            token_id='test-token-id-123',
            expires_at=timezone.now() + timedelta(days=7)
        )
        
        token.mark_as_sent()
        
        assert token.status == 'SENT'
        assert token.sent_at is not None
    
    def test_mark_as_failed(self):
        """Test mark_as_failed method."""
        site = Site.objects.create(
            name='Test Site',
            code='TEST',
            timezone='Africa/Abidjan'
        )
        
        user = User.objects.create_user(
            username='testuser@test.com',
            email='testuser@test.com',
            password='testpass123',
            default_site=site
        )
        
        token = SessionToken.objects.create(
            user=user,
            token_id='test-token-id-123',
            expires_at=timezone.now() + timedelta(days=7)
        )
        
        error_message = "Test error message"
        token.mark_as_failed(error_message)
        
        assert token.status == 'FAILED'
        assert token.error_message == error_message
        assert token.retry_count == 1
    
    def test_can_retry(self):
        """Test can_retry method."""
        site = Site.objects.create(
            name='Test Site',
            code='TEST',
            timezone='Africa/Abidjan'
        )
        
        user = User.objects.create_user(
            username='testuser@test.com',
            email='testuser@test.com',
            password='testpass123',
            default_site=site
        )
        
        # Can retry
        token = SessionToken.objects.create(
            user=user,
            token_id='test-token-id-123',
            expires_at=timezone.now() + timedelta(days=7),
            status='FAILED',
            retry_count=1
        )
        assert token.can_retry() is True
        
        # Cannot retry - too many attempts
        token.retry_count = 3
        token.save()
        assert token.can_retry() is False
        
        # Cannot retry - not failed
        token.status = 'SENT'
        token.save()
        assert token.can_retry() is False
