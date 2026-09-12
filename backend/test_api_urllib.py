#!/usr/bin/env python3
"""
Test de l'API avec urllib.
"""
import os
import sys
import django
import json
from urllib import request, parse

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth import get_user_model

def test_api_urllib():
    """Test de l'API avec urllib"""
    print("🧪 Test de l'API avec urllib...")
    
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
    
    # Tester l'API
    url = f"http://localhost:8000/api/v1/auth/users/{user.id}/"
    
    print(f"\n🔗 Test de l'API: {url}")
    
    try:
        # Créer la requête
        req = request.Request(url)
        req.add_header('Authorization', f'Bearer {token}')
        req.add_header('Content-Type', 'application/json')
        
        # Envoyer la requête
        with request.urlopen(req, timeout=10) as response:
            print(f"📊 Statut de la réponse: {response.status}")
            
            if response.status == 200:
                data = json.loads(response.read().decode('utf-8'))
                print(f"✅ Réponse reçue avec succès")
                print(f"📋 Structure de la réponse:")
                print(f"   - Clés principales: {list(data.keys())}")
                
                if 'data' in data:
                    user_data = data['data']
                    print(f"   - Clés dans 'data': {list(user_data.keys())}")
                    
                    if 'site_roles' in user_data:
                        site_roles = user_data['site_roles']
                        print(f"   - ✅ site_roles: {len(site_roles)} éléments")
                        if site_roles:
                            print(f"   - Premier site_role:")
                            print(f"     - Site: {site_roles[0]['site']['name']} ({site_roles[0]['site']['code']})")
                            print(f"     - Rôle: {site_roles[0]['role']['label']}")
                            print(f"     - Défaut: {site_roles[0]['is_default']}")
                    else:
                        print(f"   - ❌ site_roles non trouvé dans data")
                        
                    if 'sites' in user_data:
                        sites = user_data['sites']
                        print(f"   - sites: {len(sites)} éléments")
                    else:
                        print(f"   - ❌ sites non trouvé dans data")
                else:
                    print(f"   - ❌ Clé 'data' non trouvée")
                    print(f"   - Contenu complet: {json.dumps(data, indent=2)}")
            else:
                print(f"❌ Erreur API: {response.status}")
                print(f"   - Contenu: {response.read().decode('utf-8')}")
                
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")
        print(f"   - Type d'erreur: {type(e).__name__}")
    
    print("\n🎉 Test de l'API avec urllib terminé !")

if __name__ == '__main__':
    test_api_urllib()
