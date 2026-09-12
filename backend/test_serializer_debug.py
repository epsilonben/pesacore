#!/usr/bin/env python3
"""
Test de débogage du sérialiseur pour voir pourquoi il retourne sites au lieu de site_roles.
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth import get_user_model
from accounts.serializers import UserDetailSerializer, UserSerializer
from accounts.views import UserDetailView
from rest_framework.test import APIRequestFactory
from rest_framework.test import force_authenticate

def test_serializer_debug():
    """Test de débogage du sérialiseur"""
    print("🧪 Test de débogage du sérialiseur...")
    
    # Récupérer l'utilisateur de test
    User = get_user_model()
    user = User.objects.filter(username='testuser_detail').first()
    
    if not user:
        print("❌ Utilisateur de test non trouvé")
        return
    
    print(f"✅ Utilisateur de test: {user.username}")
    
    # Test 1: Sérialiseur directement
    print(f"\n🔍 Test 1: Sérialiseur UserDetailSerializer directement")
    serializer = UserDetailSerializer(user)
    user_data = serializer.data
    
    print(f"   - Clés disponibles: {list(user_data.keys())}")
    
    if 'site_roles' in user_data:
        site_roles = user_data['site_roles']
        print(f"   - ✅ site_roles: {len(site_roles)} éléments")
    else:
        print(f"   - ❌ site_roles non trouvé")
        
    if 'sites' in user_data:
        sites = user_data['sites']
        print(f"   - sites: {len(sites)} éléments")
    else:
        print(f"   - ❌ sites non trouvé")
    
    # Test 2: Vue UserDetailView
    print(f"\n🔍 Test 2: Vue UserDetailView")
    factory = APIRequestFactory()
    request = factory.get(f'/api/v1/auth/users/{user.id}/')
    force_authenticate(request, user=user)
    
    view = UserDetailView.as_view()
    response = view(request, pk=user.id)
    
    print(f"   - Statut: {response.status_code}")
    print(f"   - Sérialiseur utilisé: {view.serializer_class}")
    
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
            print(f"   - Structure directe: {list(response.data.keys())}")
    
    # Test 3: Comparaison avec UserSerializer
    print(f"\n🔍 Test 3: Comparaison avec UserSerializer")
    user_serializer = UserSerializer(user)
    user_serializer_data = user_serializer.data
    
    print(f"   - Clés UserSerializer: {list(user_serializer_data.keys())}")
    
    if 'site_roles' in user_serializer_data:
        print(f"   - ✅ site_roles trouvé dans UserSerializer")
    else:
        print(f"   - ❌ site_roles non trouvé dans UserSerializer")
        
    if 'sites' in user_serializer_data:
        sites = user_serializer_data['sites']
        print(f"   - sites dans UserSerializer: {len(sites)} éléments")
    else:
        print(f"   - ❌ sites non trouvé dans UserSerializer")
    
    print("\n🎉 Test de débogage terminé !")

if __name__ == '__main__':
    test_serializer_debug()
