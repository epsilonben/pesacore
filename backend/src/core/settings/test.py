"""
Test settings for Pesacore API.
"""
from .base import *

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': 'test_db.sqlite3',
    }
}

# Password hashers for faster tests
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.MD5PasswordHasher',
]

# Disable logging during tests
LOGGING = {
    'version': 1,
    'disable_existing_loggers': True,
}

# Test settings
TEST_RUNNER = 'django.test.runner.DiscoverRunner'

# Disable CORS for tests
CORS_ALLOW_ALL_ORIGINS = True

# Disable CSRF for tests
CSRF_TRUSTED_ORIGINS = ['http://testserver'] 