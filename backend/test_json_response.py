#!/usr/bin/env python3
"""
Test pour voir le format JSON exact de la réponse de l'API.
"""
import os
import sys
import django
import json

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth import get_user_model
from accounts.serializers import UserDetailSerializer

def test_json_response():
    """Test pour voir le format JSON exact"""
    print("🧪 Test du format JSON de la réponse...")
    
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
    
    print("\n📊 Format JSON de la réponse:")
    print("=" * 50)
    print(json.dumps(user_data, indent=2, ensure_ascii=False))
    print("=" * 50)
    
    # Vérifier la structure
    print(f"\n🔍 Structure de la réponse:")
    print(f"   - Clés principales: {list(user_data.keys())}")
    
    if 'site_roles' in user_data:
        site_roles = user_data['site_roles']
        print(f"   - site_roles: {len(site_roles)} éléments")
        if site_roles:
            print(f"   - Premier site_role: {list(site_roles[0].keys())}")
            print(f"   - Structure site: {list(site_roles[0]['site'].keys())}")
            print(f"   - Structure role: {list(site_roles[0]['role'].keys())}")
    
    if 'site_sessions' in user_data:
        print(f"   - site_sessions: {len(user_data['site_sessions'])} éléments")
    
    if 'audit_logs' in user_data:
        print(f"   - audit_logs: {len(user_data['audit_logs'])} éléments")

if __name__ == '__main__':
    test_json_response()
