#!/usr/bin/env python3
"""
Test rapide de l'API PbSettings
"""
import requests
import json

def quick_test():
    base_url = "http://localhost:8000/api/v1/settings"
    
    print("🧪 Test rapide de l'API PbSettings")
    print("=" * 40)
    
    # Test 1: Vérifier que le serveur répond
    print("1. Test de connectivité...")
    try:
        response = requests.get("http://localhost:8000/health/", timeout=5)
        print(f"   ✅ Serveur accessible (Status: {response.status_code})")
    except Exception as e:
        print(f"   ❌ Serveur non accessible: {e}")
        return
    
    # Test 2: Test de l'endpoint bulk-save
    print("2. Test de l'endpoint bulk-save...")
    try:
        test_data = {
            "settings": {
                "test_general": {
                    "company_name": "Test Company",
                    "language": "fr"
                }
            }
        }
        
        response = requests.post(
            f"{base_url}/settings/bulk-save/",
            json=test_data,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        print(f"   Status: {response.status_code}")
        if response.status_code in [200, 201]:
            print("   ✅ Endpoint bulk-save fonctionne")
            print(f"   📝 Réponse: {response.json()}")
        else:
            print(f"   ❌ Erreur: {response.text}")
            
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
    
    # Test 3: Vérifier les paramètres créés
    print("3. Vérification des paramètres...")
    try:
        response = requests.get(f"{base_url}/settings/", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ {len(data.get('results', data))} paramètres trouvés")
            for item in data.get('results', data)[:3]:  # Afficher les 3 premiers
                print(f"   📋 {item.get('setting_name', 'N/A')}: {item.get('setting_value', 'N/A')[:50]}...")
        else:
            print(f"   ❌ Erreur: {response.text}")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")

if __name__ == "__main__":
    quick_test()
