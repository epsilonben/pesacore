#!/usr/bin/env python3
"""
Test rapide pour vérifier que l'API PbSettings fonctionne après correction
"""
import requests
import json

def test_settings_api():
    base_url = "http://localhost:8000/api/v1/settings"
    
    print("🧪 Test de l'API PbSettings après correction")
    print("=" * 50)
    
    # Test 1: Vérifier que le serveur répond
    print("1. Test de connectivité...")
    try:
        response = requests.get("http://localhost:8000/health/", timeout=5)
        print(f"   ✅ Serveur accessible (Status: {response.status_code})")
    except Exception as e:
        print(f"   ❌ Serveur non accessible: {e}")
        print("   💡 Vérifiez que Docker est démarré: docker-compose up -d")
        return
    
    # Test 2: Test de l'endpoint bulk-save avec les bonnes données
    print("2. Test de l'endpoint bulk-save...")
    try:
        test_data = {
            "settings": {
                "general": {
                    "company_name": "Test Company",
                    "website": "https://test.com",
                    "language": "fr",
                    "timezone": "Africa/Abidjan",
                    "currency": "XOF"
                },
                "security": {
                    "two_factor_auth": True,
                    "multiple_sessions": False,
                    "password_min_length": 8,
                    "password_expiration_days": 90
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
            result = response.json()
            print(f"   📝 Message: {result.get('message', 'N/A')}")
            print(f"   📊 Paramètres sauvegardés: {len(result.get('results', []))}")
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
                print(f"   📋 {item.get('setting_name', 'N/A')}: {str(item.get('setting_value', 'N/A'))[:50]}...")
        else:
            print(f"   ❌ Erreur: {response.text}")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
    
    # Test 4: Test de l'endpoint by-tab
    print("4. Test de l'endpoint by-tab...")
    try:
        response = requests.get(f"{base_url}/settings/by-tab/?tab=general", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Endpoint by-tab fonctionne")
            print(f"   📝 Onglet: {data.get('tab', 'N/A')}")
            print(f"   📊 Paramètres: {len(data.get('settings', {}))}")
        else:
            print(f"   ❌ Erreur: {response.text}")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Tests terminés !")
    print("💡 Si tous les tests passent, l'API est prête à être utilisée dans l'interface web.")

if __name__ == "__main__":
    test_settings_api()
