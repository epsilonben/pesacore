#!/usr/bin/env python3
"""
Test direct du sérialiseur UserDetailSerializer.
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth import get_user_model
from accounts.serializers import UserDetailSerializer

def test_serializer_direct():
    """Test direct du sérialiseur"""
    print("🧪 Test direct du sérialiseur UserDetailSerializer...")
    
    # Récupérer l'utilisateur de test
    User = get_user_model()
    user = User.objects.filter(username='testuser_detail').first()
    
    if not user:
        print("❌ Utilisateur de test non trouvé")
        return
    
    print(f"✅ Utilisateur trouvé: {user.username}")
    
    # Tester le sérialiseur directement
    serializer = UserDetailSerializer(user)
    user_data = serializer.data
    
    print(f"\n🔍 Données sérialisées:")
    print(f"   - Clés disponibles: {list(user_data.keys())}")
    
    # Vérifier site_roles
    if 'site_roles' in user_data:
        site_roles = user_data['site_roles']
        print(f"   - site_roles: {len(site_roles)} éléments")
        if site_roles:
            print(f"   - Premier site_role: {list(site_roles[0].keys())}")
            print(f"   - Site: {site_roles[0]['site']['name']} ({site_roles[0]['site']['code']})")
            print(f"   - Rôle: {site_roles[0]['role']['label']}")
            print(f"   - Défaut: {site_roles[0]['is_default']}")
    else:
        print(f"   - ❌ site_roles non trouvé")
    
    # Vérifier sites
    if 'sites' in user_data:
        sites = user_data['sites']
        print(f"   - sites: {len(sites)} éléments")
        if sites:
            print(f"   - Premier site: {sites[0]}")
        else:
            print(f"   - ⚠️ sites est vide (c'est normal)")
    else:
        print(f"   - ❌ sites non trouvé")
    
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
    
    print("\n🎉 Test du sérialiseur terminé !")

if __name__ == '__main__':
    test_serializer_direct()
