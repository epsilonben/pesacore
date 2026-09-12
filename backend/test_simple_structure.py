#!/usr/bin/env python3
"""
Test simple pour voir la structure de la réponse.
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth import get_user_model
from accounts.serializers import UserDetailSerializer

def test_simple_structure():
    """Test simple de la structure"""
    print("🧪 Test de la structure de la réponse...")
    
    # Récupérer l'utilisateur de test
    User = get_user_model()
    user = User.objects.filter(username='testuser_detail').first()
    
    if not user:
        print("❌ Utilisateur de test non trouvé")
        return
    
    print(f"✅ Utilisateur trouvé: {user.username}")
    
    # Tester le sérialiseur
    serializer = UserDetailSerializer(user)
    user_data = serializer.data
    
    print(f"\n🔍 Structure de la réponse:")
    print(f"   - Clés principales: {list(user_data.keys())}")
    
    if 'site_roles' in user_data:
        site_roles = user_data['site_roles']
        print(f"   - site_roles: {len(site_roles)} éléments")
        if site_roles:
            print(f"   - Premier site_role: {list(site_roles[0].keys())}")
            print(f"   - Structure site: {list(site_roles[0]['site'].keys())}")
            print(f"   - Structure role: {list(site_roles[0]['role'].keys())}")
            
            # Afficher les valeurs importantes
            first_role = site_roles[0]
            print(f"\n📊 Premier site_role:")
            print(f"   - Site ID: {first_role['site']['id']}")
            print(f"   - Site Name: {first_role['site']['name']}")
            print(f"   - Site Code: {first_role['site']['code']}")
            print(f"   - Role ID: {first_role['role']['id']}")
            print(f"   - Role Name: {first_role['role']['name']}")
            print(f"   - Role Label: {first_role['role']['label']}")
            print(f"   - Is Default: {first_role['is_default']}")
            print(f"   - Created At: {first_role['created_at']}")
    
    if 'site_sessions' in user_data:
        print(f"   - site_sessions: {len(user_data['site_sessions'])} éléments")
    
    if 'audit_logs' in user_data:
        print(f"   - audit_logs: {len(user_data['audit_logs'])} éléments")
    
    # Vérifier si les données sont bien présentes
    print(f"\n✅ Vérification des données:")
    if 'site_roles' in user_data and user_data['site_roles']:
        print(f"   - Sites assignés: ✅ {len(user_data['site_roles'])} trouvés")
        for i, role in enumerate(user_data['site_roles'], 1):
            print(f"     {i}. {role['site']['name']} ({role['site']['code']}) - {role['role']['label']} - Défaut: {role['is_default']}")
    else:
        print(f"   - Sites assignés: ❌ Aucun trouvé")

if __name__ == '__main__':
    test_simple_structure()
