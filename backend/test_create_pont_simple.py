#!/usr/bin/env python3
"""
Script simple pour tester la creation d'un pont bascule
"""
import urllib.request
import urllib.parse
import json

def test_create_pont():
    """Test simple de creation d'un pont bascule"""
    
    # URL de l'API
    url = 'http://localhost:8000/api/v1/weighing/api/ponts-bascule/'
    
    # Donnees minimales pour le test
    pont_data = {
        'name': 'Pont Test Simple',
        'tenant_id': '1',  # UUID du tenant
        'site_id': '7',    # UUID du site
        'location': 'Localisation test',
        'description': 'Description test simple',
        'is_default': False,
        'status': 'active'
    }
    
    # Headers
    headers = {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer test_token'  # Token de test
    }
    
    # Requete
    req = urllib.request.Request(
        url,
        data=json.dumps(pont_data).encode('utf-8'),
        headers=headers
    )
    
    try:
        with urllib.request.urlopen(req) as response:
            print(f"✅ Succes! Status: {response.status}")
            response_data = response.read().decode()
            print(f"📄 Reponse: {response_data}")
    except urllib.error.HTTPError as e:
        print(f"❌ Erreur HTTP: {e.code}")
        error_response = e.read().decode()
        print(f"📄 Details: {error_response}")
    except Exception as e:
        print(f"❌ Erreur: {e}")

if __name__ == '__main__':
    print("🧪 Test de creation d'un pont bascule...")
    test_create_pont()
