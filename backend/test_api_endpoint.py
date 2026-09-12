#!/usr/bin/env python3
"""
Test de l'endpoint API utilisateur.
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
from accounts.serializers import UserDetailSerializer

def test_api_endpoint():
    """Test de l'endpoint API"""
    print("🧪 Test de l'endpoint API utilisateur...")
    
    # Créer un utilisateur de test
    User = get_user_model()
    user = User.objects.first()
    
    if not user:
        print("❌ Aucun utilisateur trouvé dans la base")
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
    
    if response.status_code == 200:
        print("✅ API fonctionne correctement")
        
        # Vérifier la structure de la réponse
        data = response.data
        if 'data' in data:
            user_data = data['data']
            print(f"📊 Données utilisateur:")
            print(f"   - ID: {user_data.get('id')}")
            print(f"   - Username: {user_data.get('username')}")
            print(f"   - Nom: {user_data.get('full_name')}")
            
            # Vérifier les sites assignés
            site_roles = user_data.get('site_roles', [])
            print(f"📊 Sites assignés: {len(site_roles)}")
            
            for i, site_role in enumerate(site_roles, 1):
                print(f"   {i}. Site: {site_role['site']['name']} ({site_role['site']['code']})")
                print(f"      Rôle: {site_role['role']['label']}")
                print(f"      Défaut: {site_role['is_default']}")
                print(f"      Assigné le: {site_role['created_at']}")
            
            # Vérifier les sessions
            site_sessions = user_data.get('site_sessions', [])
            print(f"📊 Sessions: {len(site_sessions)}")
            
            # Vérifier les logs d'audit
            audit_logs = user_data.get('audit_logs', [])
            print(f"📊 Logs d'audit: {len(audit_logs)}")
            
        else:
            print("⚠️ Structure de réponse inattendue:", data)
            
    else:
        print(f"❌ Erreur API: {response.status_code}")
        if hasattr(response, 'data'):
            print(f"📊 Détails: {response.data}")
    
    print("\n🎉 Test de l'endpoint terminé !")

if __name__ == '__main__':
    test_api_endpoint()
