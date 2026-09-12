#!/usr/bin/env python3
"""
Test pour vérifier la réponse HTTP réelle de l'API.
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

def test_http_response():
    """Test de la réponse HTTP réelle"""
    print("🧪 Test de la réponse HTTP réelle...")
    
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
    print(f"📊 Type de réponse: {type(response)}")
    
    if hasattr(response, 'data'):
        print(f"📊 Données de la réponse:")
        print(f"   - Type: {type(response.data)}")
        print(f"   - Clés: {list(response.data.keys()) if isinstance(response.data, dict) else 'Pas un dict'}")
        
        # Vérifier la structure
        if isinstance(response.data, dict):
            if 'site_roles' in response.data:
                site_roles = response.data['site_roles']
                print(f"   - site_roles: {len(site_roles)} éléments")
                if site_roles:
                    print(f"   - Premier site_role: {list(site_roles[0].keys())}")
            else:
                print(f"   - ❌ site_roles non trouvé dans la réponse")
                
            if 'sites' in response.data:
                sites = response.data['sites']
                print(f"   - sites: {len(sites)} éléments")
            else:
                print(f"   - ❌ sites non trouvé dans la réponse")
    else:
        print("❌ Pas de données dans la réponse")
    
    print("\n🎉 Test HTTP terminé !")

if __name__ == '__main__':
    test_http_response()
