#!/usr/bin/env python3
"""
Script de test pour vérifier les endpoints de l'API PbSettings
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/v1/settings"

def test_endpoints():
    """Test des endpoints de l'API"""
    
    print("🧪 Test des endpoints PbSettings")
    print("=" * 50)
    
    # Test 1: Liste des paramètres
    print("\n1. Test GET /settings/")
    try:
        response = requests.get(f"{BASE_URL}/settings/")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ Endpoint accessible")
            data = response.json()
            print(f"   📊 Nombre de paramètres: {len(data.get('results', data))}")
        else:
            print(f"   ❌ Erreur: {response.text}")
    except Exception as e:
        print(f"   ❌ Erreur de connexion: {e}")
    
    # Test 2: Endpoint bulk-save
    print("\n2. Test POST /settings/bulk-save/")
    try:
        test_data = {
            "settings": {
                "test_setting": {
                    "value": "test",
                    "description": "Paramètre de test"
                }
            }
        }
        response = requests.post(
            f"{BASE_URL}/settings/bulk-save/",
            json=test_data,
            headers={'Content-Type': 'application/json'}
        )
        print(f"   Status: {response.status_code}")
        if response.status_code in [200, 201]:
            print("   ✅ Endpoint bulk-save accessible")
            print(f"   📝 Réponse: {response.json()}")
        else:
            print(f"   ❌ Erreur: {response.text}")
    except Exception as e:
        print(f"   ❌ Erreur de connexion: {e}")
    
    # Test 3: Endpoint by-tab
    print("\n3. Test GET /settings/by-tab/?tab=general")
    try:
        response = requests.get(f"{BASE_URL}/settings/by-tab/?tab=general")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ Endpoint by-tab accessible")
            print(f"   📝 Réponse: {response.json()}")
        else:
            print(f"   ❌ Erreur: {response.text}")
    except Exception as e:
        print(f"   ❌ Erreur de connexion: {e}")
    
    # Test 4: Endpoint save-tab
    print("\n4. Test POST /settings/save-tab/")
    try:
        test_data = {
            "tab": "test",
            "settings": {
                "test_field": "test_value"
            }
        }
        response = requests.post(
            f"{BASE_URL}/settings/save-tab/",
            json=test_data,
            headers={'Content-Type': 'application/json'}
        )
        print(f"   Status: {response.status_code}")
        if response.status_code in [200, 201]:
            print("   ✅ Endpoint save-tab accessible")
            print(f"   📝 Réponse: {response.json()}")
        else:
            print(f"   ❌ Erreur: {response.text}")
    except Exception as e:
        print(f"   ❌ Erreur de connexion: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Tests terminés !")

if __name__ == "__main__":
    test_endpoints()
