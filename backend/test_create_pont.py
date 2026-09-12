#!/usr/bin/env python3
"""
Script pour tester la création d'un pont bascule via l'API
"""
import urllib.request
import urllib.parse
import json

def test_create_pont_bascule():
    """Teste la création d'un pont bascule"""
    
    # 1. Connexion pour obtenir le token
    print("🔐 Tentative de connexion...")
    
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    
    login_req = urllib.request.Request(
        'http://localhost:8000/api/v1/authentication/login/',
        data=json.dumps(login_data).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    
    try:
        with urllib.request.urlopen(login_req) as response:
            login_response = json.loads(response.read().decode())
            if 'data' in login_response and 'access_token' in login_response['data']:
                token = login_response['data']['access_token']
                print("   ✅ Connexion réussie ! Token obtenu")
            else:
                print("   ❌ Erreur: Pas de token dans la réponse")
                print(f"   📄 Réponse: {login_response}")
                return
    except Exception as e:
        print(f"   ❌ Erreur de connexion: {e}")
        return
    
    # 2. Test de création d'un pont bascule
    print("\n🧪 Test de création d'un pont bascule...")
    
    pont_data = {
        'name': 'Pont Test API',
        'tenant_id': '1',  # UUID du tenant
        'site_id': '7',    # UUID du site
        'location': 'Localisation test',
        'description': 'Description test',
        'is_default': False,
        'status': 'active',
        'ws_url': 'ws://127.0.0.1:9090/weight',
        'port': 9090,
        'scale_unit': 'kg',
        'scale_precision': 2,
        'stability_threshold': 0.01,
        'reconnect_enabled': True,
        'reconnect_max_attempts': 5,
        'reconnect_delay': 1000,
        'network_ip_address': '127.0.0.1',
        'network_subnet': '255.255.255.0',
        'network_gateway': '192.168.1.1',
        'network_dns': '8.8.8.8',
        'require_authentication': True
    }
    
    create_req = urllib.request.Request(
        'http://localhost:8000/api/v1/weighing/api/ponts-bascule/',
        data=json.dumps(pont_data).encode('utf-8'),
        headers={
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {token}'
        }
    )
    
    try:
        with urllib.request.urlopen(create_req) as response:
            create_response = json.loads(response.read().decode())
            print(f"   ✅ Création réussie ! Status: {response.status}")
            print(f"   📄 Réponse: {json.dumps(create_response, indent=2)}")
    except urllib.error.HTTPError as e:
        error_response = e.read().decode()
        print(f"   ❌ Erreur HTTP: {e.code} - {error_response}")
        try:
            error_json = json.loads(error_response)
            print(f"   📄 Détails: {json.dumps(error_json, indent=2)}")
        except:
            print(f"   📄 Réponse brute: {error_response}")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")

if __name__ == "__main__":
    test_create_pont_bascule()
