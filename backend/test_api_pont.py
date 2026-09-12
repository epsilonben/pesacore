#!/usr/bin/env python
"""
Test de l'API Pont Bascule
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'src.settings')
django.setup()

from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()

def test_api_pont_bascule():
    """Test de l'API Pont Bascule"""
    
    # Créer un client API
    client = APIClient()
    
    # Récupérer un utilisateur et créer un token
    user = User.objects.first()
    if not user:
        print("❌ Aucun utilisateur trouvé")
        return
    
    refresh = RefreshToken.for_user(user)
    access_token = str(refresh.access_token)
    
    # Configurer l'authentification
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
    
    # URL de l'API
    url = '/api/v1/pont-bascule/ponts-bascule/'
    
    # Données de test
    data = {
        'name': 'Pont Test API',
        'tenant': 1,  # ID du tenant
        'site': 7,    # ID du site
        'location': 'Zone Test API',
        'description': 'Pont de test via API'
    }
    
    print(f"📝 Test de création via API...")
    print(f"   URL: {url}")
    print(f"   Données: {data}")
    
    # Test de création
    response = client.post(url, data, format='json')
    
    print(f"📊 Réponse:")
    print(f"   Status: {response.status_code}")
    print(f"   Contenu: {response.content.decode()}")
    
    if response.status_code == 201:
        print("✅ Création réussie via API!")
        pont_data = response.json()
        print(f"   ID: {pont_data.get('id')}")
        print(f"   Code: {pont_data.get('code')}")
        
        # Nettoyer
        delete_url = f"{url}{pont_data.get('id')}/"
        delete_response = client.delete(delete_url)
        if delete_response.status_code == 204:
            print("✅ Pont supprimé")
        else:
            print(f"⚠️ Erreur lors de la suppression: {delete_response.status_code}")
    else:
        print("❌ Échec de la création via API")
        if response.status_code == 400:
            print(f"   Erreur 400: {response.json()}")

if __name__ == '__main__':
    test_api_pont_bascule()
