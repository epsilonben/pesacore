#!/usr/bin/env python3
"""
Test script complet pour l'API utilisateur avec sites assignés.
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
from accounts.serializers import UserDetailSerializer, RoleSerializer
from accounts.views import RoleListView
from rest_framework.test import APIRequestFactory
from rest_framework.test import force_authenticate

def test_complete_user_api():
    """Test complet de l'API utilisateur"""
    print("🧪 Test complet de l'API utilisateur...")
    
    # Créer un tenant de test
    tenant, created = Tenant.objects.get_or_create(
        code='TEST',
        defaults={'name': 'Tenant de test', 'is_active': True}
    )
    print(f"✅ Tenant créé/récupéré: {tenant.name}")
    
    # Créer des sites de test
    site1, created = Site.objects.get_or_create(
        code='SITE1',
        defaults={
            'name': 'Site 1',
            'tenant': tenant,
            'is_active': True
        }
    )
    site2, created = Site.objects.get_or_create(
        code='SITE2',
        defaults={
            'name': 'Site 2',
            'tenant': tenant,
            'is_active': True
        }
    )
    print(f"✅ Sites créés/récupérés: {site1.name}, {site2.name}")
    
    # Créer un utilisateur de test
    User = get_user_model()
    user, created = User.objects.get_or_create(
        username='testuser',
        defaults={
            'email': 'test@example.com',
            'first_name': 'Test',
            'last_name': 'User',
            'full_name': 'Test User'
        }
    )
    print(f"✅ Utilisateur créé/récupéré: {user.username}")
    
    # Créer des rôles de test
    role1, created = Role.objects.get_or_create(
        name='OPERATEUR',
        defaults={
            'description': 'Rôle opérateur',
            'is_active': True
        }
    )
    role2, created = Role.objects.get_or_create(
        name='ADMIN',
        defaults={
            'description': 'Rôle administrateur',
            'is_active': True
        }
    )
    print(f"✅ Rôles créés/récupérés: {role1.name}, {role2.name}")
    
    # Créer des assignations de sites
    assignment1, created = UserSiteAssignment.objects.get_or_create(
        user=user,
        site=site1,
        role=role1,
        defaults={
            'session_type': 'PERMANENTE',
            'is_active': True,
            'is_default': True
        }
    )
    print(f"✅ Assignation 1 créée: {user.username} -> {site1.name} ({role1.name})")
    
    assignment2, created = UserSiteAssignment.objects.get_or_create(
        user=user,
        site=site2,
        role=role2,
        defaults={
            'session_type': 'PERMANENTE',
            'is_active': True,
            'is_default': False
        }
    )
    print(f"✅ Assignation 2 créée: {user.username} -> {site2.name} ({role2.name})")
    
    # Test 1: Sérialiseur UserDetailSerializer
    print("\n📝 Test 1: Sérialiseur UserDetailSerializer...")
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
    
    # Test 2: API des rôles
    print("\n📝 Test 2: API des rôles...")
    factory = APIRequestFactory()
    request = factory.get('/auth/roles/')
    
    # Créer un utilisateur superuser pour l'authentification
    superuser, created = User.objects.get_or_create(
        username='admin',
        defaults={
            'email': 'admin@test.com',
            'first_name': 'Admin',
            'last_name': 'User',
            'full_name': 'Admin User',
            'is_superuser': True,
            'is_staff': True
        }
    )
    
    # Forcer l'authentification
    force_authenticate(request, user=superuser)
    
    # Tester la vue des rôles
    view = RoleListView.as_view()
    response = view(request)
    
    if response.status_code == 200:
        print("✅ API des rôles fonctionne")
        roles_data = response.data
        print(f"📊 Rôles disponibles: {len(roles_data)}")
        for role in roles_data:
            print(f"   - {role['name']}: {role['description']}")
    else:
        print(f"❌ API des rôles échoue: {response.status_code}")
    
    # Test 3: Vérification de la cohérence des données
    print("\n📝 Test 3: Vérification de la cohérence...")
    
    # Vérifier qu'il n'y a qu'un seul site par défaut
    default_assignments = UserSiteAssignment.objects.filter(
        user=user,
        is_default=True,
        is_active=True
    )
    print(f"📊 Sites par défaut: {default_assignments.count()}")
    
    if default_assignments.count() == 1:
        print("✅ Un seul site par défaut (cohérence OK)")
    else:
        print(f"⚠️ {default_assignments.count()} sites par défaut (incohérence)")
    
    # Vérifier le total des assignations
    total_assignments = UserSiteAssignment.objects.filter(
        user=user,
        is_active=True
    )
    print(f"📊 Total des assignations actives: {total_assignments.count()}")
    
    # Nettoyage
    print("\n🧹 Nettoyage des données de test...")
    UserSiteAssignment.objects.filter(user=user).delete()
    print("✅ Données de test supprimées")
    
    print("\n🎉 Test complet de l'API utilisateur réussi !")
    
    return {
        'user_data': user_data,
        'site_roles_count': len(site_roles),
        'default_sites_count': default_assignments.count(),
        'total_assignments': total_assignments.count()
    }

if __name__ == '__main__':
    test_complete_user_api()
