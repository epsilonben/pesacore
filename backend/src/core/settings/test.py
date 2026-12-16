"""
Test settings for Pesacore API.
"""
from .base import *

# Use PostgreSQL in Docker so PostgreSQL-specific migrations can run.
DATABASES['default']['TEST'] = {
    'NAME': 'test_pont_bascule',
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

# Les tests d'isolation ne doivent pas être bloqués par le rate-limit global.
REST_FRAMEWORK = {
    **REST_FRAMEWORK,
    'DEFAULT_THROTTLE_CLASSES': (),
}
