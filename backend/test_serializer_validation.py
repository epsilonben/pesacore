#!/usr/bin/env python3
"""
Test simple de validation du sérialiseur UserSiteAssignmentSerializer.
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from administration.serializers import UserSiteAssignmentSerializer
from administration.models import UserSiteAssignment
from django.contrib.auth import get_user_model
from sitesmgmt.models import Site
from accounts.models import Role

def test_serializer_validation():
    """Test de validation du sérialiseur"""
    print("🧪 Test de validation du sérialiseur UserSiteAssignmentSerializer...")
    print("=" * 70)
    
    # Récupérer l'utilisateur de test
    User = get_user_model()
    user = User.objects.filter(username='testuser_detail').first()
    
    if not user:
        print("❌ Utilisateur de test non trouvé")
        return
    
    print(f"✅ Utilisateur de test: {user.username} (ID: {user.id})")
    
    # Récupérer un site et un rôle pour les tests
    site = Site.objects.first()
    role = Role.objects.first()
    
    if not site or not role:
        print("❌ Site ou rôle non trouvé")
        return
    
    print(f"✅ Site de test: {site.name} (ID: {site.id})")
    print(f"✅ Rôle de test: {role.name} (ID: {role.id})")
    
    # Test 1: Validation des données de base
    print("\n📋 Test 1: Validation des données de base")
    print("-" * 40)
    
    data = {
        'user': user.id,
        'site': site.id,
        'role': role.id,
        'session_type': 'PERMANENTE',
        'is_default': False
    }
    
    print(f"   - Données à valider: {data}")
    
    serializer = UserSiteAssignmentSerializer(data=data)
    is_valid = serializer.is_valid()
    
    print(f"   - Validation: {'✅ Valide' if is_valid else '❌ Invalide'}")
    
    if not is_valid:
        print(f"   - Erreurs: {serializer.errors}")
    
    # Test 2: Validation avec session temporaire
    print("\n📋 Test 2: Validation avec session temporaire")
    print("-" * 40)
    
    from django.utils import timezone
    now = timezone.now()
    
    data_temporaire = {
        'user': user.id,
        'site': site.id,
        'role': role.id,
        'session_type': 'TEMPORAIRE',
        'starts_at': now,
        'ends_at': now + timezone.timedelta(days=7),
        'is_default': False
    }
    
    print(f"   - Données à valider: {data_temporaire}")
    
    serializer_temporaire = UserSiteAssignmentSerializer(data=data_temporaire)
    is_valid_temporaire = serializer_temporaire.is_valid()
    
    print(f"   - Validation: {'✅ Valide' if is_valid_temporaire else '❌ Invalide'}")
    
    if not is_valid_temporaire:
        print(f"   - Erreurs: {serializer_temporaire.errors}")
    
    # Test 3: Validation avec site par défaut
    print("\n📋 Test 3: Validation avec site par défaut")
    print("-" * 40)
    
    data_default = {
        'user': user.id,
        'site': site.id,
        'role': role.id,
        'session_type': 'PERMANENTE',
        'is_default': True
    }
    
    print(f"   - Données à valider: {data_default}")
    
    serializer_default = UserSiteAssignmentSerializer(data=data_default)
    is_valid_default = serializer_default.is_valid()
    
    print(f"   - Validation: {'✅ Valide' if is_valid_default else '❌ Invalide'}")
    
    if not is_valid_default:
        print(f"   - Erreurs: {serializer_default.errors}")
    
    # Test 4: Vérifier les champs du sérialiseur
    print("\n📋 Test 4: Champs du sérialiseur")
    print("-" * 40)
    
    print(f"   - Champs définis: {serializer.fields.keys()}")
    print(f"   - Champs Meta: {serializer.Meta.fields}")
    print(f"   - Champs en lecture seule: {serializer.Meta.read_only_fields}")
    
    # Test 5: Vérifier le modèle
    print("\n📋 Test 5: Modèle UserSiteAssignment")
    print("-" * 40)
    
    model_fields = [field.name for field in UserSiteAssignment._meta.fields]
    print(f"   - Champs du modèle: {model_fields}")
    
    # Vérifier si is_default existe
    if 'is_default' in model_fields:
        print("   ✅ Champ 'is_default' existe dans le modèle")
    else:
        print("   ❌ Champ 'is_default' manquant dans le modèle")
    
    print("\n🎉 Tests de validation terminés !")

if __name__ == '__main__':
    test_serializer_validation()
