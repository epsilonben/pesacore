#!/usr/bin/env python3
"""
Test de l'endpoint API réel pour voir quelle vue est appelée.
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
from accounts.views import UserDetailView, UserListView
from accounts.serializers import UserDetailSerializer, UserSerializer

def test_api_real_endpoint():
    """Test de l'endpoint API réel"""
    print("🧪 Test de l'endpoint API réel...")
    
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
    
    # Appeler la vue UserDetailView
    print(f"\n🔍 Test de UserDetailView:")
    view = UserDetailView.as_view()
    response = view(request, pk=user.id)
    
    print(f"   - Statut: {response.status_code}")
    print(f"   - Sérialiseur utilisé: UserDetailSerializer")
    
    if hasattr(response, 'data'):
        print(f"   - Clés de la réponse: {list(response.data.keys())}")
        
        if 'data' in response.data:
            user_data = response.data['data']
            print(f"   - Clés dans 'data': {list(user_data.keys())}")
            
            if 'site_roles' in user_data:
                site_roles = user_data['site_roles']
                print(f"   - ✅ site_roles: {len(site_roles)} éléments")
            else:
                print(f"   - ❌ site_roles non trouvé dans data")
                
            if 'sites' in user_data:
                sites = user_data['sites']
                print(f"   - sites: {len(sites)} éléments")
            else:
                print(f"   - ❌ sites non trouvé dans data")
        else:
            print(f"   - ❌ Clé 'data' non trouvée")
    
    # Tester aussi UserListView pour comparaison
    print(f"\n🔍 Test de UserListView (pour comparaison):")
    list_request = factory.get('/api/v1/auth/users/')
    force_authenticate(list_request, user=user)
    
    list_view = UserListView.as_view()
    list_response = list_view(list_request)
    
    print(f"   - Statut: {list_response.status_code}")
    print(f"   - Sérialiseur utilisé: UserSerializer")
    
    if hasattr(list_response, 'data'):
        print(f"   - Clés de la réponse: {list(list_response.data.keys())}")
        
        if 'results' in list_response.data:
            results = list_response.data['results']
            if results:
                first_user = results[0]
                print(f"   - Clés du premier utilisateur: {list(first_user.keys())}")
                
                if 'site_roles' in first_user:
                    print(f"   - ✅ site_roles trouvé dans UserListView")
                else:
                    print(f"   - ❌ site_roles non trouvé dans UserListView")
    
    print("\n🎉 Test de l'endpoint API réel terminé !")

if __name__ == '__main__':
    test_api_real_endpoint()
