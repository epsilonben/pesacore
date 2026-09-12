#!/usr/bin/env python3
"""
Test simple de l'API avec l'utilisateur ID 6.
"""
import os
import sys
import django
import json

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory
from rest_framework.test import force_authenticate
from accounts.views import UserDetailView

def test_user_id_6():
    """Test de l'API avec l'utilisateur ID 6"""
    print("🧪 Test de l'API avec l'utilisateur ID 6...")
    
    # Récupérer l'utilisateur de test
    User = get_user_model()
    user = User.objects.filter(id=6).first()
    
    if not user:
        print("❌ Utilisateur avec ID 6 non trouvé")
        return
    
    print(f"✅ Utilisateur trouvé: {user.username} (ID: {user.id})")
    
    # Créer une requête API
    factory = APIRequestFactory()
    request = factory.get(f'/api/v1/auth/users/{user.id}/')
    
    # Authentifier la requête
    force_authenticate(request, user=user)
    
    # Appeler la vue UserDetailView
    view = UserDetailView.as_view()
    response = view(request, pk=user.id)
    
    print(f"\n📊 Résultats du test:")
    print(f"   - Statut de la réponse: {response.status_code}")
    print(f"   - Sérialiseur utilisé: UserDetailSerializer")
    
    if hasattr(response, 'data'):
        print(f"   - Clés de la réponse: {list(response.data.keys())}")
        
        # Vérifier la structure des données
        if 'site_roles' in response.data:
            site_roles = response.data['site_roles']
            print(f"   - ✅ site_roles: {len(site_roles)} éléments")
            
            if site_roles:
                print(f"   - Premier site_role:")
                print(f"     - Site: {site_roles[0]['site']['name']} ({site_roles[0]['site']['code']})")
                print(f"     - Rôle: {site_roles[0]['role']['label']}")
                print(f"     - Défaut: {site_roles[0]['is_default']}")
                print(f"     - Créé le: {site_roles[0]['created_at']}")
        else:
            print(f"   - ❌ site_roles non trouvé")
            
        if 'sites' in response.data:
            sites = response.data['sites']
            print(f"   - sites: {len(sites)} éléments")
        else:
            print(f"   - ❌ sites non trouvé")
            
        # Afficher toutes les clés disponibles
        print(f"\n🔍 Toutes les clés disponibles:")
        for key, value in response.data.items():
            if isinstance(value, list):
                print(f"   - {key}: {len(value)} éléments")
            else:
                print(f"   - {key}: {value}")
                
        # Vérifier les assignations dans la base
        print(f"\n🔍 Vérification des assignations dans la base:")
        from administration.models import UserSiteAssignment
        assignments = UserSiteAssignment.objects.filter(user=user, is_active=True)
        print(f"   - Assignations actives trouvées: {assignments.count()}")
        
        for assignment in assignments:
            print(f"     - Site: {assignment.site.name} ({assignment.site.code})")
            print(f"       Rôle: {assignment.role.name}")
            print(f"       Défaut: {assignment.is_default}")
            print(f"       Actif: {assignment.is_active}")
            print(f"       Créé le: {assignment.created_at}")
    else:
        print("   - ❌ Pas de données dans la réponse")
    
    print("\n🎉 Test terminé !")

if __name__ == '__main__':
    test_user_id_6()
