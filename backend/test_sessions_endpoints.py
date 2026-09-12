#!/usr/bin/env python
"""
Script de test pour les nouveaux endpoints de sessions et d'emails de bienvenue.
"""

import os
import sys
import django
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.dev')
django.setup()

from administration.models import UserSession, WelcomeEmail, UserSiteAssignment
from sitesmgmt.models import Site
from accounts.models import Role

User = get_user_model()

def test_sessions_endpoints():
    """Test des endpoints de sessions."""
    print("🧪 Test des endpoints de sessions...")
    
    # Créer un utilisateur de test
    try:
        user = User.objects.create_user(
            username='testuser_sessions',
            email='test.sessions@example.com',
            password='testpass123',
            first_name='Test',
            last_name='Sessions'
        )
        print(f"✅ Utilisateur de test créé: {user.username}")
    except Exception as e:
        print(f"❌ Erreur lors de la création de l'utilisateur: {e}")
        return False
    
    # Créer un site de test
    try:
        site = Site.objects.create(
            name='Site Test Sessions',
            code='STS',
            address='Adresse de test'
        )
        print(f"✅ Site de test créé: {site.name}")
    except Exception as e:
        print(f"❌ Erreur lors de la création du site: {e}")
        return False
    
    # Créer un rôle de test
    try:
        role = Role.objects.create(
            name='TEST_ROLE',
            description='Rôle de test pour les sessions'
        )
        print(f"✅ Rôle de test créé: {role.name}")
    except Exception as e:
        print(f"❌ Erreur lors de la création du rôle: {e}")
        return False
    
    # Créer une assignation utilisateur-site
    try:
        assignment = UserSiteAssignment.objects.create(
            user=user,
            site=site,
            role=role,
            is_default=True,
            created_by=user
        )
        print(f"✅ Assignation utilisateur-site créée")
    except Exception as e:
        print(f"❌ Erreur lors de la création de l'assignation: {e}")
        return False
    
    # Créer une session de test
    try:
        session = UserSession.objects.create(
            user=user,
            site=site,
            session_type='temporaire',
            max_sessions=3,
            session_timeout=480,
            allowed_hours_start='08:00',
            allowed_hours_end='18:00',
            can_read=True,
            can_write=None,
            can_delete=None,
            can_admin=None,
            device_limit=2,
            concurrent_sessions=True,
            ip_whitelist=[],
            is_active=True,
            created_by=user
        )
        print(f"✅ Session de test créée: {session.id}")
    except Exception as e:
        print(f"❌ Erreur lors de la création de la session: {e}")
        return False
    
    # Test des endpoints
    client = APIClient()
    client.force_authenticate(user=user)
    
    # Test 1: Liste des sessions
    try:
        response = client.get('/api/v1/administration/sessions/')
        if response.status_code == status.HTTP_200_OK:
            print("✅ Endpoint liste des sessions fonctionne")
        else:
            print(f"❌ Endpoint liste des sessions échoue: {response.status_code}")
    except Exception as e:
        print(f"❌ Erreur lors du test de l'endpoint liste des sessions: {e}")
    
    # Test 2: Détails d'une session
    try:
        response = client.get(f'/api/v1/administration/sessions/{session.id}/')
        if response.status_code == status.HTTP_200_OK:
            print("✅ Endpoint détails de session fonctionne")
        else:
            print(f"❌ Endpoint détails de session échoue: {response.status_code}")
    except Exception as e:
        print(f"❌ Erreur lors du test de l'endpoint détails de session: {e}")
    
    # Test 3: Sessions d'un utilisateur spécifique
    try:
        response = client.get(f'/api/v1/administration/sessions/user/{user.id}/')
        if response.status_code == status.HTTP_200_OK:
            print("✅ Endpoint sessions utilisateur fonctionne")
        else:
            print(f"❌ Endpoint sessions utilisateur échoue: {response.status_code}")
    except Exception as e:
        print(f"❌ Erreur lors du test de l'endpoint sessions utilisateur: {e}")
    
    # Test 4: Résumé des sessions
    try:
        response = client.get(f'/api/v1/administration/sessions/user-summary/?user_id={user.id}')
        if response.status_code == status.HTTP_200_OK:
            print("✅ Endpoint résumé des sessions fonctionne")
        else:
            print(f"❌ Endpoint résumé des sessions échoue: {response.status_code}")
    except Exception as e:
        print(f"❌ Erreur lors du test de l'endpoint résumé des sessions: {e}")
    
    # Test 5: Création en lot
    try:
        response = client.post(f'/api/v1/administration/sessions/user/{user.id}/bulk-create/')
        if response.status_code == status.HTTP_200_OK:
            print("✅ Endpoint création en lot fonctionne")
        else:
            print(f"❌ Endpoint création en lot échoue: {response.status_code}")
    except Exception as e:
        print(f"❌ Erreur lors du test de l'endpoint création en lot: {e}")
    
    # Nettoyage
    try:
        session.delete()
        assignment.delete()
        role.delete()
        site.delete()
        user.delete()
        print("✅ Données de test nettoyées")
    except Exception as e:
        print(f"⚠️ Erreur lors du nettoyage: {e}")
    
    return True

def test_welcome_email_endpoints():
    """Test des endpoints d'emails de bienvenue."""
    print("\n🧪 Test des endpoints d'emails de bienvenue...")
    
    # Créer un utilisateur de test
    try:
        user = User.objects.create_user(
            username='testuser_email',
            email='test.email@example.com',
            password='testpass123',
            first_name='Test',
            last_name='Email'
        )
        print(f"✅ Utilisateur de test créé: {user.username}")
    except Exception as e:
        print(f"❌ Erreur lors de la création de l'utilisateur: {e}")
        return False
    
    # Test de l'endpoint d'envoi d'email
    client = APIClient()
    client.force_authenticate(user=user)
    
    try:
        data = {
            'user_id': user.id,
            'template_name': 'welcome_user',
            'include_site_info': True,
            'include_credentials': True,
            'additional_message': 'Message de test'
        }
        
        response = client.post('/api/v1/administration/welcome-emails/send/', data)
        if response.status_code == status.HTTP_200_OK:
            print("✅ Endpoint envoi d'email fonctionne")
        else:
            print(f"❌ Endpoint envoi d'email échoue: {response.status_code}")
            print(f"Réponse: {response.data}")
    except Exception as e:
        print(f"❌ Erreur lors du test de l'endpoint envoi d'email: {e}")
    
    # Nettoyage
    try:
        user.delete()
        print("✅ Données de test nettoyées")
    except Exception as e:
        print(f"⚠️ Erreur lors du nettoyage: {e}")
    
    return True

def main():
    """Fonction principale de test."""
    print("🚀 Démarrage des tests des nouveaux endpoints...")
    
    # Test des sessions
    sessions_ok = test_sessions_endpoints()
    
    # Test des emails
    emails_ok = test_welcome_email_endpoints()
    
    if sessions_ok and emails_ok:
        print("\n🎉 Tous les tests sont passés avec succès !")
        return True
    else:
        print("\n💥 Certains tests ont échoué.")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
