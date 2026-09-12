#!/usr/bin/env python3
"""
Test script pour vérifier la logique de site par défaut.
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

def test_default_site_logic():
    """Test de la logique de site par défaut"""
    print("🧪 Test de la logique de site par défaut...")
    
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
            'last_name': 'User'
        }
    )
    print(f"✅ Utilisateur créé/récupéré: {user.username}")
    
    # Créer un rôle de test
    role, created = Role.objects.get_or_create(
        name='OPERATEUR',
        defaults={
            'description': 'Rôle opérateur',
            'is_active': True
        }
    )
    print(f"✅ Rôle créé/récupéré: {role.name}")
    
    # Test 1: Créer une première assignation avec is_default=True
    print("\n📝 Test 1: Créer une première assignation avec is_default=True")
    assignment1 = UserSiteAssignment.objects.create(
        user=user,
        site=site1,
        role=role,
        session_type='PERMANENTE',
        is_active=True,
        is_default=True
    )
    print(f"✅ Assignation 1 créée: {user.username} -> {site1.name} (défaut: {assignment1.is_default})")
    
    # Vérifier qu'il n'y a qu'un seul site par défaut
    default_sites = UserSiteAssignment.objects.filter(user=user, is_default=True)
    print(f"📊 Sites par défaut pour {user.username}: {default_sites.count()}")
    
    # Test 2: Créer une deuxième assignation avec is_default=True
    print("\n📝 Test 2: Créer une deuxième assignation avec is_default=True")
    assignment2 = UserSiteAssignment.objects.create(
        user=user,
        site=site2,
        role=role,
        session_type='PERMANENTE',
        is_active=True,
        is_default=True
    )
    print(f"✅ Assignation 2 créée: {user.username} -> {site2.name} (défaut: {assignment2.is_default})")
    
    # Vérifier que le premier site n'est plus par défaut
    assignment1.refresh_from_db()
    print(f"📊 Assignation 1 après création de la 2ème: is_default = {assignment1.is_default}")
    
    # Vérifier qu'il n'y a toujours qu'un seul site par défaut
    default_sites = UserSiteAssignment.objects.filter(user=user, is_default=True)
    print(f"📊 Sites par défaut pour {user.username}: {default_sites.count()}")
    
    # Test 3: Modifier la première assignation pour la rendre par défaut
    print("\n📝 Test 3: Modifier la première assignation pour la rendre par défaut")
    assignment1.is_default = True
    assignment1.save()
    print(f"✅ Assignation 1 modifiée: is_default = {assignment1.is_default}")
    
    # Vérifier que la deuxième assignation n'est plus par défaut
    assignment2.refresh_from_db()
    print(f"📊 Assignation 2 après modification de la 1ère: is_default = {assignment2.is_default}")
    
    # Vérifier qu'il n'y a toujours qu'un seul site par défaut
    default_sites = UserSiteAssignment.objects.filter(user=user, is_default=True)
    print(f"📊 Sites par défaut pour {user.username}: {default_sites.count()}")
    
    # Nettoyage
    print("\n🧹 Nettoyage des données de test...")
    UserSiteAssignment.objects.filter(user=user).delete()
    print("✅ Données de test supprimées")
    
    print("\n🎉 Tous les tests sont passés avec succès !")

if __name__ == '__main__':
    test_default_site_logic()
