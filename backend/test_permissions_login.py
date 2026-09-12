#!/usr/bin/env python
"""
Script pour tester la connexion et la récupération des permissions.
"""
import os
import sys
import django
import requests
import json

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.dev')
sys.path.append('/app/src')
django.setup()

def test_login_and_permissions():
    """Tester la connexion et la récupération des permissions."""
    base_url = "http://localhost:8000/api/v1"
    
    # Test avec un utilisateur admin
    username = "admin"
    password = "admin123"  # Mot de passe par défaut
    
    print(f"🔐 Test de connexion avec l'utilisateur: {username}")
    
    # 1. Connexion
    login_data = {
        "username": username,
        "password": password
    }
    
    try:
        response = requests.post(f"{base_url}/auth/login/", json=login_data)
        print(f"Status de connexion: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success') and data.get('data', {}).get('access_token'):
                token = data['data']['access_token']
                print("✅ Connexion réussie!")
                
                # 2. Test des permissions
                headers = {"Authorization": f"Bearer {token}"}
                
                print("\n📋 Test des endpoints de permissions...")
                
                # Test user-permissions
                try:
                    perm_response = requests.get(f"{base_url}/weighing/permissions/user-permissions/", headers=headers)
                    print(f"User permissions status: {perm_response.status_code}")
                    if perm_response.status_code == 200:
                        print("✅ Endpoint user-permissions accessible")
                    else:
                        print(f"❌ Erreur user-permissions: {perm_response.text}")
                except Exception as e:
                    print(f"❌ Erreur user-permissions: {e}")
                
                # Test user-roles
                try:
                    roles_response = requests.get(f"{base_url}/weighing/permissions/user-roles/", headers=headers)
                    print(f"User roles status: {roles_response.status_code}")
                    if roles_response.status_code == 200:
                        print("✅ Endpoint user-roles accessible")
                    else:
                        print(f"❌ Erreur user-roles: {roles_response.text}")
                except Exception as e:
                    print(f"❌ Erreur user-roles: {e}")
                
                # Test my-permissions
                try:
                    my_perm_response = requests.get(f"{base_url}/weighing/permissions/user-permissions/my_permissions/", headers=headers)
                    print(f"My permissions status: {my_perm_response.status_code}")
                    if my_perm_response.status_code == 200:
                        print("✅ Endpoint my-permissions accessible")
                        print(f"Réponse: {my_perm_response.json()}")
                    else:
                        print(f"❌ Erreur my-permissions: {my_perm_response.text}")
                except Exception as e:
                    print(f"❌ Erreur my-permissions: {e}")
                
            else:
                print(f"❌ Échec de connexion: {data}")
        else:
            print(f"❌ Erreur de connexion: {response.text}")
            
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")

if __name__ == '__main__':
    test_login_and_permissions()
