"""
Development settings for Pesacore API.
"""
from .base import *

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

# Hosts
ALLOWED_HOSTS = ['*']

# Logging level
LOG_LEVEL = 'DEBUG'

# CORS for development - Configuration spécifique pour résoudre les problèmes CORS
CORS_ALLOW_ALL_ORIGINS = False  # Désactivé pour éviter les conflits
CORS_ALLOWED_ORIGINS = [
    'http://localhost:3000',
    'http://127.0.0.1:3000',
    'https://localhost:3000',
    'https://127.0.0.1:3000',
    'http://localhost:5173',  # Vite default port
    'http://127.0.0.1:5173',
    'https://localhost:5173',
    'https://127.0.0.1:5173',
    'http://localhost:5174',  # Site public PESACORE
    'http://127.0.0.1:5174',
    'https://localhost:5174',
    'https://127.0.0.1:5174',
    'http://localhost:8080',  # Alternative port
    'http://127.0.0.1:8080',
    'https://localhost:8080',
    'https://127.0.0.1:8080',
    'https://api.local.ci',
    'http://api.local.ci',
]

# Autoriser les credentials (cookies, headers d'authentification)
CORS_ALLOW_CREDENTIALS = True

# Autoriser tous les headers nécessaires
CORS_ALLOW_HEADERS = [
    "accept",
    "accept-encoding", 
    "authorization",
    "content-type",
    "dnt",
    "origin",
    "user-agent",
    "x-csrftoken",
    "x-requested-with",
    "x-tenant-id",  # Headers multi-tenant
    "x-site-id",    # Headers multi-tenant
    "x-client-session-key",  # Suivi des sessions navigateur (JWT)
]

# Autoriser toutes les méthodes HTTP
CORS_ALLOW_METHODS = [
    "DELETE",
    "GET",
    "OPTIONS",
    "PATCH",
    "POST",
    "PUT",
]

# Exposer les headers nécessaires
CORS_EXPOSE_HEADERS = [
    "content-type",
    "x-tenant-id",
    "x-site-id",
]

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# Database logging
LOGGING['loggers']['django.db.backends'] = {
    'level': 'DEBUG',
    'handlers': ['console'],
    'propagate': False,
}

# Email backend for development - Utiliser SMTP pour les tests
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'

# CSRF configuration for development
CSRF_TRUSTED_ORIGINS = [
    'http://localhost:3000', 
    'http://127.0.0.1:3000',
    'https://localhost:3000',
    'https://127.0.0.1:3000',
    'https://api.local.ci',
    'http://api.local.ci'
]

SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False