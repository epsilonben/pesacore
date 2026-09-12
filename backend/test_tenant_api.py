#!/usr/bin/env python3
"""
Script de test pour l'API de gestion des tenants
"""
import os
import sys
import django
import requests
import json

# Configuration Django
sys.path.append('/app/src')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.dev')
django.setup()

from django.contrib.auth import get_user_model
from django.test import Client
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()

def test_tenant_api():
    """Tester l'API de gestion des tenants"""
    
    print("🧪 Test de l'API de gestion des tenants")
    print("=" * 50)
    
    # Créer un utilisateur de test avec des permissions
    try:
        # Vérifier si l'utilisateur existe déjà
        user = User.objects.filter(username='test_admin').first()
        if not user:
            user = User.objects.create_user(
                username='test_admin',
                email='test@admin.com',
                password='testpassword123',
                first_name='Test',
                last_name='Admin',
                is_staff=True,
                is_superuser=True
            )
            print(f"✅ Utilisateur de test créé: {user.username}")
        else:
            print(f"✅ Utilisateur de test existant: {user.username}")
        
        # Créer un token JWT
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        
        print(f"✅ Token JWT généré")
        
        # Tester l'API avec le token
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }
        
        # Test 1: Lister les tenants
        print("\n📋 Test 1: Lister les tenants")
        try:
            response = requests.get('http://localhost:8000/api/v1/platform/tenants/', headers=headers)
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Succès: {len(data.get('data', []))} tenant(s) trouvé(s)")
                print(f"Réponse: {json.dumps(data, indent=2)}")
            else:
                print(f"❌ Erreur: {response.text}")
        except Exception as e:
            print(f"❌ Erreur de connexion: {e}")
        
        # Test 2: Créer un tenant
        print("\n🏗️ Test 2: Créer un tenant")
        tenant_data = {
            "tenant": {
                "name": "Test Tenant",
                "code": "TEST",
                "description": "Tenant de test",
                "contact_email": "test@tenant.com",
                "contact_phone": "+33 1 23 45 67 89"
            },
            "admin": {
                "username": "tenant_admin",
                "email": "admin@tenant.com",
                "first_name": "Tenant",
                "last_name": "Admin",
                "password": "adminpassword123"
            },
            "default_site": {
                "name": "Site Principal",
                "code": "SITE001",
                "site_type": "WAREHOUSE",
                "address": "123 Rue de Test, Paris",
                "contact_email": "site@tenant.com",
                "contact_phone": "+33 1 23 45 67 90"
            }
        }
        
        try:
            response = requests.post(
                'http://localhost:8000/api/v1/platform/tenants/', 
                headers=headers,
                json=tenant_data
            )
            print(f"Status: {response.status_code}")
            if response.status_code in [200, 201]:
                data = response.json()
                print(f"✅ Succès: Tenant créé")
                print(f"Réponse: {json.dumps(data, indent=2)}")
            else:
                print(f"❌ Erreur: {response.text}")
        except Exception as e:
            print(f"❌ Erreur de connexion: {e}")
        
        print("\n🎉 Tests terminés")
        
    except Exception as e:
        print(f"❌ Erreur générale: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_tenant_api()
