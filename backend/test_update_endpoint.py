#!/usr/bin/env python
import os
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.simple')
django.setup()

from accounts.models import User
from accounts.serializers import UserUpdateSerializer

print("🧪 Test de l'endpoint de mise à jour avec des données réelles...")

try:
    # Récupérer un utilisateur
    user = User.objects.first()
    if user:
        print(f"✅ Utilisateur trouvé: {user.username} (ID: {user.id})")
        print(f"   Prénom actuel: {user.first_name}")
        print(f"   Nom actuel: {user.last_name}")
        print(f"   Nom complet actuel: {user.full_name}")
        print(f"   Email actuel: {user.email}")
        print(f"   Téléphone actuel: {user.phone}")
        
        # Tester le sérialiseur avec des données de test
        print(f"\n🔧 Test du sérialiseur avec données de test...")
        
        test_data = {
            'first_name': 'Test Prénom',
            'last_name': 'Test Nom',
            'full_name': 'Test Prénom Test Nom',
            'email': 'test@example.com',
            'phone': '+22501234567'
        }
        
        serializer = UserUpdateSerializer(user, data=test_data, partial=True)
        if serializer.is_valid():
            print("✅ Sérialiseur valide")
            print(f"   Données validées: {serializer.validated_data}")
            
            # Tester la sauvegarde
            try:
                updated_user = serializer.save()
                print("✅ Utilisateur mis à jour avec succès")
                print(f"   Nouveau prénom: {updated_user.first_name}")
                print(f"   Nouveau nom: {updated_user.last_name}")
                print(f"   Nouveau nom complet: {updated_user.full_name}")
                
                # Restaurer les valeurs originales
                user.first_name = 'Test'
                user.last_name = 'User'
                user.full_name = 'Test User'
                user.email = 'testuser@example.com'
                user.phone = '+22501234567'
                user.save()
                print("✅ Valeurs originales restaurées")
                
            except Exception as e:
                print(f"❌ Erreur lors de la sauvegarde: {e}")
                
        else:
            print("❌ Sérialiseur invalide")
            print(f"   Erreurs: {serializer.errors}")
            
    else:
        print("❌ Aucun utilisateur trouvé dans la base")
        
except Exception as e:
    print(f"❌ Erreur: {e}")

print("\n🎯 Test terminé")
