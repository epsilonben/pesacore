"""
Base Django settings for Pesacore API.
"""
import os
from pathlib import Path
from datetime import timedelta
from urllib.parse import urlparse

from dotenv import load_dotenv

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent

# Load backend/.env when present (compose also injects env vars)
load_dotenv(BASE_DIR / '.env')

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-change-me-in-production')

# Application definition
DJANGO_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',
]

THIRD_PARTY_APPS = [
    'rest_framework',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    'drf_spectacular',
    'django_filters',
    'corsheaders',
]

LOCAL_APPS = [
    'core.apps.CoreConfig',
    'accounts',
    'sitesmgmt',
    'authentication',
    'weighing',
    'pont_bascule',  # App pour la gestion des ponts bascule
    'notifications',
    'administration',  # App pour les assignations et rôles
    'settings',  # App pour la gestion des paramètres de la plateforme
    'platformmgmt',  # App pour la gestion de la plateforme multi-tenant
    'public_site',  # Site public — demandes d'accès / contact
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'core.middlewares.SessionActivityMiddleware',  # Middleware pour prolonger la session uniquement si actif
    'core.middleware.ActiveSiteMiddleware',  # Middleware pour le contexte multi-tenant
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'core.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'core.wsgi.application'

# Database
# https://docs.djangoproject.com/en/5.0/ref/settings/#databases
def _postgres_config():
    """Prefer POSTGRES_* env vars; fall back to DATABASE_URL if set."""
    if os.environ.get('POSTGRES_DB') or not os.environ.get('DATABASE_URL'):
        return {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.environ.get('POSTGRES_DB', 'pont_bascule'),
            'USER': os.environ.get('POSTGRES_USER', 'pont_bascule'),
            'PASSWORD': os.environ.get('POSTGRES_PASSWORD', 'pont_bascule'),
            'HOST': os.environ.get('POSTGRES_HOST', 'db'),
            'PORT': os.environ.get('POSTGRES_PORT', '5432'),
        }

    parsed = urlparse(os.environ['DATABASE_URL'])
    return {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': (parsed.path or '/pont_bascule').lstrip('/') or 'pont_bascule',
        'USER': parsed.username or 'pont_bascule',
        'PASSWORD': parsed.password or 'pont_bascule',
        'HOST': parsed.hostname or 'db',
        'PORT': str(parsed.port or 5432),
    }


DATABASES = {'default': _postgres_config()}

# Password validation
# https://docs.djangoproject.com/en/5.0/ref/settings/#auth-password-validators
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
# https://docs.djangoproject.com/en/5.0/topics/i18n/
LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Africa/Abidjan'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.0/howto/static-files/
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Additional locations of static files (only if directory exists)
_STATIC_DIR = BASE_DIR / 'src' / 'static'
STATICFILES_DIRS = [_STATIC_DIR] if _STATIC_DIR.is_dir() else []

# Media files
MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
# https://docs.djangoproject.com/en/5.0/ref/settings/#default-auto-field
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Custom User Model
AUTH_USER_MODEL = 'accounts.User'

# Sites Framework
SITE_ID = 1

# Django REST Framework
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'core.authentication.TenantJWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    'DEFAULT_PAGINATION_CLASS': 'core.utils.pagination.StandardResultsSetPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_FILTER_BACKENDS': (
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ),
    'DEFAULT_THROTTLE_CLASSES': (
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ),
    'DEFAULT_THROTTLE_RATES': {
        'anon': '60/minute',
        'user': '120/minute',
        'public_form': '10/hour',
        'login': '10/minute',
    },
    'DEFAULT_SCHEMA_CLASS': 'core.openapi.PesacoreAutoSchema',
}

# Destinataires des notifications de demandes site public (emails séparés par des virgules)
PUBLIC_SITE_NOTIFY_EMAILS = os.environ.get(
    'PUBLIC_SITE_NOTIFY_EMAILS',
    'contact@pesacore.ci',
)
PUBLIC_SITE_CC_EMAILS = os.environ.get(
    'PUBLIC_SITE_CC_EMAILS',
    'commercial@pesacore.ci',
)

# JWT Settings
# Les variables d'environnement SIMPLE_JWT_*_LIFETIME sont interprétées en JOURS.
# Défaut commercial : access 1 jour, refresh 7 jours, rotation + blacklist.
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(days=int(os.environ.get('SIMPLE_JWT_ACCESS_TOKEN_LIFETIME', 1))),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=int(os.environ.get('SIMPLE_JWT_REFRESH_TOKEN_LIFETIME', 7))),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'VERIFYING_KEY': None,
    'AUDIENCE': None,
    'ISSUER': None,
    'JWK_URL': None,
    'LEEWAY': 0,
    'AUTH_HEADER_TYPES': ('Bearer',),
    'AUTH_HEADER_NAME': 'HTTP_AUTHORIZATION',
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
    'USER_AUTHENTICATION_RULE': 'rest_framework_simplejwt.authentication.default_user_authentication_rule',
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
    'TOKEN_TYPE_CLAIM': 'token_type',
    'TOKEN_USER_CLASS': 'rest_framework_simplejwt.models.TokenUser',
    'JTI_CLAIM': 'jti',
    'SLIDING_TOKEN_REFRESH_EXP_CLAIM': 'refresh_exp',
    'SLIDING_TOKEN_LIFETIME': timedelta(minutes=5),
    'SLIDING_TOKEN_REFRESH_LIFETIME': timedelta(days=1),
}

# drf-spectacular
SPECTACULAR_SETTINGS = {
    'TITLE': 'API Pesacore',
    'DESCRIPTION': 'Plateforme de gestion de pesées industrielles',
    'VERSION': '1.0.0',
    "SCHEMA_PATH_PREFIX": r"/api",
    'SERVE_INCLUDE_SCHEMA': False,
    'SERVERS': [
        {'url': '/api', 'description': 'API Server'},
    ],
    'COMPONENT_SPLIT_REQUEST': True,
    # Les exigences de sécurité OpenAPI référencent un schéma, pas sa définition.
    'SECURITY': [{'Bearer': []}],
    'ENUM_NAME_OVERRIDES': {
        'AccessLevelEnum': 'accounts.models.Permission.ACCESS_LEVEL_CHOICES',
        'SitesmgmtSessionTypeEnum': 'sitesmgmt.models.UserSiteAssignment.SESSION_TYPE_CHOICES',
        'AdministrationSessionTypeEnum': 'administration.models.UserSession.SESSION_TYPE_CHOICES',
        'WeighingTicketStatusEnum': 'weighing.models.WeighingTicket.STATUS_CHOICES',
        'WeighingStepStatusEnum': [
            ('PENDING', 'En attente'),
            ('IN_PROGRESS', 'En cours'),
            ('COMPLETED', 'Terminee'),
            ('ERROR', 'Erreur'),
        ],
        'EmailStatusEnum': 'weighing.models.Email.STATUT_CHOICES',
        'PontBasculeStatusEnum': 'pont_bascule.models.PontBascule.STATUS_CHOICES',
        'WelcomeEmailStatusEnum': 'administration.models.WelcomeEmail.STATUS_CHOICES',
        'TenantInvitationStatusEnum': 'platformmgmt.models.TenantInvitation.STATUS_CHOICES',
        'AccessRequestStatusEnum': 'public_site.models.AccessRequest.Status',
        'ProduitTypeEnum': 'weighing.models.TypeProduit',
        'ConditionnementTypeEnum': [
            ('sac', 'Sac'),
            ('carton', 'Carton'),
            ('bidon', 'Bidon'),
            ('palette', 'Palette'),
            ('autre', 'Autre'),
        ],
        'ClientTypeEnum': [
            ('agro-industrie', 'Agro-industrie'),
            ('commerce-international', 'Commerce international'),
            ('distribution-locale', 'Distribution locale'),
            ('export-specialise', 'Export specialise'),
            ('import-export', 'Import-Export'),
            ('particulier', 'Particulier'),
        ],
        'ExportateurTypeEnum': [
            ('entreprise-privee', 'Entreprise privee'),
            ('cooperative', 'Cooperative'),
            ('negociant', 'Negociant'),
            ('grossiste', 'Grossiste'),
            ('importateur', 'Importateur'),
            ('autre', 'Autre'),
        ],
        'AutocompleteValueTypeEnum': 'weighing.models.AutocompleteValue.TYPE_CHOICES',
        'RealTimeNotificationTypeEnum': 'notifications.models.RealTimeNotificationType',
        'RemorqueStatutEnum': [
            ('actif', 'Actif'),
            ('maintenance', 'En maintenance'),
            ('hors-service', 'Hors service'),
        ],
        'ReferentielStatutEnum': [
            ('actif', 'Actif'),
            ('inactif', 'Inactif'),
        ],
        'CampagneStatutEnum': 'weighing.models.StatutCampagne',
        'PeseeStatutEnum': 'weighing.models.StatutPesee',
        'TicketStatutEnum': [
            ('GENERE', 'Genere'),
            ('IMPRIME', 'Imprime'),
            ('ENVOYE', 'Envoye par email'),
            ('ERREUR', 'Erreur'),
        ],
        'MagasinStatutEnum': [
            ('ACTIF', 'Actif'),
            ('INACTIF', 'Inactif'),
            ('MAINTENANCE', 'Maintenance'),
            ('FERME', 'Fermé'),
        ],
        'ConvoyeurStatutEnum': [
            ('ACTIF', 'Actif'),
            ('INACTIF', 'Inactif'),
            ('SUSPENDU', 'Suspendu'),
            ('BLOQUE', 'Bloque'),
        ],
        'StockStatutEnum': [
            ('ACTIF', 'Actif'),
            ('INACTIF', 'Inactif'),
            ('BLOQUE', 'Bloqué'),
        ],
        'LotStatutEnum': 'weighing.traceability_models.StatutLot',
        'LotPathRunStatutEnum': 'weighing.traceability_models.StatutPathRun',
        'StepRunStatutEnum': 'weighing.traceability_models.StatutStepRun',
        'MagasinTransferStatutEnum': 'weighing.traceability_models.StatutTransfert',
        'SalesDossierStatutEnum': 'weighing.traceability_models.StatutDossierCommercial',
        'TypeOperationEnum': 'weighing.traceability_models.TypeOperation',
        'SalesDossierTypeOperationEnum': 'weighing.traceability_models.TypeDossierCommercial',
        'ModeTarificationEnum': 'weighing.traceability_models.ModeTarification',
        'SmartUserModeEnum': [
            ('create', 'create'),
            ('select', 'select'),
        ],
        'SalesModeTarificationEnum': [
            ('TONNAGE', 'TONNAGE'),
            ('FORFAIT', 'FORFAIT'),
        ],
    },
    'TAGS': [
        {'name': 'auth', 'description': 'Authentification et gestion des utilisateurs'},
        {'name': 'sites', 'description': 'Gestion multi-site'},
        {'name': 'weighing', 'description': 'Gestion des pesées'},
        {'name': 'notifications', 'description': 'Système de notifications'},
    ],
}

# CORS
CORS_ALLOWED_ORIGINS = os.environ.get('CORS_ALLOWED_ORIGINS', 'http://localhost:3000,http://127.0.0.1:3000,https://api.local.ci').split(',')
CORS_ALLOW_CREDENTIALS = True

# Autoriser certains headers
CORS_ALLOW_HEADERS = [
    "accept", "accept-encoding", "authorization", "content-type",
    "dnt", "origin", "user-agent", "x-csrftoken", "x-requested-with",
    "x-tenant-id", "x-site-id",  # Headers multi-tenant
    "x-client-session-key",  # Suivi des sessions navigateur (JWT)
]

# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'json': {
            '()': 'core.logging.JsonFormatter',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'json',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': os.environ.get('LOG_LEVEL', 'INFO'),
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': os.environ.get('LOG_LEVEL', 'INFO'),
            'propagate': False,
        },
        'django.db.backends': {
            'level': 'WARNING',
        },
        'weighing.permissions': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
        'core.permissions': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}

# Structlog configuration
import structlog

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ]
)

# Security
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'

# CSRF
CSRF_TRUSTED_ORIGINS = os.environ.get('CSRF_TRUSTED_ORIGINS', 'http://localhost:3000,http://127.0.0.1:3000').split(',')
CSRF_COOKIE_SECURE = False  # Set to True in production with HTTPS
CSRF_USE_SESSIONS = False
CSRF_COOKIE_HTTPONLY = False

# Session
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
SESSION_COOKIE_AGE = int(os.environ.get('SESSION_COOKIE_AGE', 7200))  # 2 heures en secondes
SESSION_EXPIRE_AT_BROWSER_CLOSE = False
SESSION_SAVE_EVERY_REQUEST = True 

# Configuration des emails (EMAIL_* ou alias SMTP_* / MAIL_*)
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = os.environ.get('EMAIL_HOST') or os.environ.get('SMTP_HOST', 'localhost')
EMAIL_PORT = int(os.environ.get('EMAIL_PORT') or os.environ.get('SMTP_PORT', 587))
_smtp_security = (os.environ.get('SMTP_SECURITY') or '').lower()
EMAIL_USE_TLS = os.environ.get(
    'EMAIL_USE_TLS',
    'True' if _smtp_security in ('', 'starttls', 'tls') else 'False',
).lower() == 'true'
EMAIL_USE_SSL = os.environ.get(
    'EMAIL_USE_SSL',
    'True' if _smtp_security == 'ssl' else 'False',
).lower() == 'true'
EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER') or os.environ.get('SMTP_USER', '')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD') or os.environ.get('SMTP_PASSWORD', '')
MAIL_FROM_NAME = os.environ.get('MAIL_FROM_NAME', 'PESACORE')
MAIL_FROM_ADDRESS = (
    os.environ.get('MAIL_FROM_ADDRESS')
    or os.environ.get('DEFAULT_FROM_EMAIL')
    or 'no-reply@pesacore.ci'
)
DEFAULT_FROM_EMAIL = (
    f'{MAIL_FROM_NAME} <{MAIL_FROM_ADDRESS}>' if MAIL_FROM_NAME else MAIL_FROM_ADDRESS
)

# URL du frontend pour les liens dans les emails
FRONTEND_URL = os.environ.get('FRONTEND_URL', default='https://app.pontbascule.ci')

# Nom du site pour les emails
SITE_NAME = os.environ.get('SITE_NAME', default='Pesacore')

# Configuration des templates d'emails
EMAIL_TEMPLATES = {
    'welcome_user': {
        'subject': 'Bienvenue sur Pesacore',
        'template': 'emails/welcome_user.html'
    },
    'welcome_admin': {
        'subject': 'Bienvenue Administrateur - Pesacore',
        'template': 'emails/welcome_admin.html'
    },
    'welcome_supervisor': {
        'subject': 'Bienvenue Superviseur - Pesacore',
        'template': 'emails/welcome_supervisor.html'
    }
} 