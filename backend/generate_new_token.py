#!/usr/bin/env python
import os
import sys
import django

# Add the backend directory to the Python path
sys.path.append('/app')

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.development')
django.setup()

from django.contrib.auth import get_user_model, authenticate
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()

def generate_new_token():
    """Générer un nouveau token pour les tests."""
    print("🔑 Génération d'un nouveau token...")
    
    try:
        # Récupérer l'utilisateur
        user = User.objects.get(username='epsilonben')
        print(f"👤 Utilisateur: {user.username} ({user.email})")
        
        # Vérifier l'authentification
        authenticated_user = authenticate(username='epsilonben', password='admin123')
        
        if authenticated_user:
            print("✅ Authentification réussie")
            
            # Générer les tokens
            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)
            refresh_token = str(refresh)
            
            print(f"\n🔑 NOUVEAU TOKEN D'ACCÈS:")
            print(f"{access_token}")
            print(f"\n🔄 TOKEN DE RENOUVELLEMENT:")
            print(f"{refresh_token}")
            
            return access_token
        else:
            print("❌ Authentification échouée")
            return None
            
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return None

if __name__ == "__main__":
    generate_new_token()
