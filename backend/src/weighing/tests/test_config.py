"""
Configuration et utilitaires pour les tests de l'application weighing.
"""
import os
import django
from django.conf import settings

# Configuration Django pour les tests
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

# Configuration des tests
TEST_CONFIG = {
    'DATABASE': 'default',
    'CACHE': 'default',
    'EMAIL_BACKEND': 'django.core.mail.backends.locmem.EmailBackend',
    'PASSWORD_HASHERS': [
        'django.contrib.auth.hashers.MD5PasswordHasher',
    ],
    'MIDDLEWARE': [
        'django.middleware.security.SecurityMiddleware',
        'django.contrib.sessions.middleware.SessionMiddleware',
        'django.middleware.common.CommonMiddleware',
        'django.middleware.csrf.CsrfViewMiddleware',
        'django.contrib.auth.middleware.AuthenticationMiddleware',
        'django.contrib.messages.middleware.MessageMiddleware',
        'django.middleware.clickjacking.XFrameOptionsMiddleware',
    ],
}

# Données de test communes
COMMON_TEST_DATA = {
    'user': {
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'testpass123',
        'first_name': 'Test',
        'last_name': 'User'
    },
    'pont_bascule': {
        'nom': 'Pont Test',
        'site_id': 1,
        'tenant_id': 1,
        'statut': 'OPERATIONNEL'
    },
    'camion': {
        'immatriculation': 'TEST123',
        'marque': 'Test Marque',
        'modele': 'Test Modèle',
        'capacité': '20000.00',
        'propriétaire': 'Test Propriétaire'
    },
    'chauffeur': {
        'nom': 'Test Chauffeur',
        'prénom': 'Test Prénom',
        'numéro_permis': 'TEST123456',
        'téléphone': '+22501234567'
    },
    'produit': {
        'nom': 'Test Produit',
        'type': 'ANACARDE',
        'description': 'Produit de test'
    },
    'fournisseur': {
        'nom': 'Test Fournisseur',
        'type': 'COOPERATIVE',
        'téléphone': '+22501234567',
        'email': 'fournisseur@test.com'
    }
}

# URLs de test
TEST_URLS = {
    'pesee_list': 'weighing:pesee-list',
    'pesee_detail': 'weighing:pesee-detail',
    'pesee_marquer_completee': 'weighing:pesee-marquer-completee',
    'pesee_ajouter_observation': 'weighing:pesee-ajouter-observation',
    'pesee_refuser': 'weighing:pesee-refuser',
    'pesees_en_attente_tare': 'weighing:pesees-en-attente-tare',
    'pesees_statistiques': 'weighing:pesees-statistiques'
}
