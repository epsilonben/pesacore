#!/usr/bin/env python3
"""
Test simple de l'API utilisateur.
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth import get_user_model
from accounts.serializers import UserDetailSerializer

def test_simple_api():
    """Test simple de l'API"""
    print("🧪 Test simple de l'API utilisateur...")
    
    # Récupérer le premier utilisateur
    User = get_user_model()
    try:
        user = User.objects.first()
        if user:
            print(f"✅ Utilisateur trouvé: {user.username}")
            
            # Tester le sérialiseur
            serializer = UserDetailSerializer(user)
            user_data = serializer.data
            
            print(f"📊 Données sérialisées:")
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
            
            print("\n🎉 Test simple réussi !")
            
        else:
            print("❌ Aucun utilisateur trouvé dans la base")
            
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_simple_api()
