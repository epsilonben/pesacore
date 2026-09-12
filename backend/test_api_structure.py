#!/usr/bin/env python3
"""
Test pour vérifier la structure de la réponse de l'API.
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory
from rest_framework.test import force_authenticate
from accounts.views import UserDetailView

def test_api_structure():
    """Test de la structure de l'API"""
    print("🧪 Test de la structure de l'API...")
    
    # Récupérer l'utilisateur de test
    User = get_user_model()
    user = User.objects.filter(username='testuser_detail').first()
    
    if not user:
        print("❌ Utilisateur de test non trouvé")
        return
    
    print(f"✅ Utilisateur de test: {user.username}")
    
    # Créer une requête API
    factory = APIRequestFactory()
    request = factory.get(f'/api/v1/auth/users/{user.id}/')
    
    # Authentifier la requête
    force_authenticate(request, user=user)
    
    # Appeler la vue
    view = UserDetailView.as_view()
    response = view(request, pk=user.id)
    
    print(f"📊 Statut de la réponse: {response.status_code}")
    
    if hasattr(response, 'data'):
        print(f"📊 Structure de la réponse:")
        print(f"   - Clés principales: {list(response.data.keys())}")
        
        if 'data' in response.data:
            user_data = response.data['data']
            print(f"   - Clés dans 'data': {list(user_data.keys())}")
            
            if 'site_roles' in user_data:
                site_roles = user_data['site_roles']
                print(f"   - site_roles: {len(site_roles)} éléments")
                if site_roles:
                    print(f"   - Premier site_role: {list(site_roles[0].keys())}")
                    print(f"   - Site: {site_roles[0]['site']['name']} ({site_roles[0]['site']['code']})")
                    print(f"   - Rôle: {site_roles[0]['role']['label']}")
                    print(f"   - Défaut: {site_roles[0]['is_default']}")
            else:
                print(f"   - ❌ site_roles non trouvé dans data")
                
            if 'sites' in user_data:
                sites = user_data['sites']
                print(f"   - sites: {len(sites)} éléments")
            else:
                print(f"   - ❌ sites non trouvé dans data")
        else:
            print(f"   - ❌ Clé 'data' non trouvée dans la réponse")
    else:
        print("❌ Pas de données dans la réponse")
    
    print("\n🎉 Test de structure terminé !")

if __name__ == '__main__':
    test_api_structure()
