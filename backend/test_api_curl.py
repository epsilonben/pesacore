#!/usr/bin/env python3
"""
Test simple de l'API avec curl.
"""
import os
import sys
import django
import subprocess

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth import get_user_model

def test_api_curl():
    """Test de l'API avec curl"""
    print("🧪 Test de l'API avec curl...")
    
    # Récupérer l'utilisateur de test
    User = get_user_model()
    user = User.objects.filter(username='testuser_detail').first()
    
    if not user:
        print("❌ Utilisateur de test non trouvé")
        return
    
    print(f"✅ Utilisateur de test: {user.username} (ID: {user.id})")
    
    # Créer un token d'authentification simple
    from rest_framework_simplejwt.tokens import AccessToken
    token = AccessToken.for_user(user)
    
    print(f"🔑 Token créé: {token}")
    
    # Construire la commande curl
    url = f"http://localhost:8000/api/v1/auth/users/{user.id}/"
    headers = f"-H 'Authorization: Bearer {token}'"
    
    print(f"\n🔗 URL de test: {url}")
    print(f"📋 Commande curl:")
    print(f"curl -X GET '{url}' {headers}")
    
    print(f"\n⚠️  Note: Ce test nécessite que le serveur Django soit en cours d'exécution")
    print(f"   et accessible sur http://localhost:8000")
    
    print(f"\n🎯 Résultat attendu:")
    print(f"   - site_roles: 2 éléments avec sites assignés")
    print(f"   - sites: 0 éléments (vide)")
    
    print(f"\n🎉 Test de l'API avec curl terminé !")

if __name__ == '__main__':
    test_api_curl()
