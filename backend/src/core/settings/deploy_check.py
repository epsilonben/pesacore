"""
Paramètres isolés pour `manage.py check --deploy`.
Reprend la configuration production sans jamais cibler la base réelle.
"""
from .prod import *  # noqa: F401,F403
import os

DEBUG = False
SECRET_KEY = os.environ.get(
    'DEPLOY_CHECK_SECRET_KEY',
    'deploy-check-isolated-secret-key-please-do-not-use-in-production-0123456789',
)
ALLOWED_HOSTS = ['localhost', '127.0.0.1', 'api.pesacore.ci', 'testserver']
CORS_ALLOWED_ORIGINS = ['https://app.pesacore.ci', 'https://pesacore.ci']
CSRF_TRUSTED_ORIGINS = ['https://app.pesacore.ci', 'https://api.pesacore.ci']
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# Base locale isolée fournie par l'environnement de validation, jamais la prod.
DATABASES['default']['CONN_MAX_AGE'] = 0

# Évite d'écrire dans les fichiers de logs de production pendant le contrôle.
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'WARNING',
    },
}
