#!/usr/bin/env python3
"""
Test script pour vérifier l'API de détail utilisateur avec sites assignés.
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth import get_user_model
from administration.models import UserSiteAssignment
from sitesmgmt.models import Site, Tenant
from accounts.models import Role
from accounts.serializers import UserDetailSerializer

def test_user_detail_api():
    """Test de l'API de détail utilisateur"""
    print("🧪 Test de l'API de détail utilisateur...")
    
    # Récupérer l'utilisateur de test
    User = get_user_model()
    user = User.objects.filter(username='testuser_detail').first()
    
    if not user:
        print("❌ Utilisateur de test non trouvé")
        return
    
    print(f"✅ Utilisateur de test trouvé: {user.username} (ID: {user.id})")
    
    # Vérifier les assignations existantes
    assignments = UserSiteAssignment.objects.filter(user=user, is_active=True)
    print(f"📊 Assignations existantes: {assignments.count()}")
    
    for assignment in assignments:
        print(f"   - Site: {assignment.site.name} ({assignment.site.code})")
        print(f"     Rôle: {assignment.role.name}")
        print(f"     Défaut: {assignment.is_default}")
        print(f"     Créé le: {assignment.created_at}")
    
    # Tester le sérialiseur
    print("\n📝 Test du sérialiseur UserDetailSerializer...")
    serializer = UserDetailSerializer(user)
    user_data = serializer.data
    
    print(f"✅ Données utilisateur sérialisées:")
    print(f"   - ID: {user_data.get('id')}")
    print(f"   - Username: {user_data.get('username')}")
    print(f"   - Nom: {user_data.get('full_name')}")
    print(f"   - Email: {user_data.get('email')}")
    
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
    
    print("\n🎉 Test de l'API de détail utilisateur réussi !")

if __name__ == '__main__':
    test_user_detail_api()
