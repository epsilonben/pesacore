#!/usr/bin/env python3
"""
Test simple de connectivité pour l'API des Ponts Bascule
"""

import requests

def test_connectivity():
    """Test simple de connectivité"""
    print("🔌 Test de connectivité à l'API...")
    
    try:
        # Test de base sans authentification
        response = requests.get("http://localhost:8000/api/")
        print(f"✅ Connectivité OK - Status: {response.status_code}")
        return True
    except requests.exceptions.ConnectionError:
        print("❌ Impossible de se connecter à l'API")
        print("   Vérifiez que le serveur Django est en cours d'exécution")
        return False
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

def test_endpoints_availability():
    """Test de disponibilité des endpoints"""
    print("\n📡 Test de disponibilité des endpoints...")
    
    endpoints = [
        "/api/ponts-bascule/",
        "/api/sites/",
        "/api/sites/tenants/"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"http://localhost:8000{endpoint}")
            if response.status_code in [200, 401, 403]:  # 401/403 = authentification requise (normal)
                print(f"✅ {endpoint} - Status: {response.status_code}")
            else:
                print(f"⚠️ {endpoint} - Status: {response.status_code}")
        except Exception as e:
            print(f"❌ {endpoint} - Erreur: {e}")

def main():
    """Fonction principale"""
    print("🚀 Test de connectivité de l'API des Ponts Bascule")
    print("=" * 50)
    
    if test_connectivity():
        test_endpoints_availability()
    
    print("\n" + "=" * 50)
    print("💡 Si tous les tests sont OK, vous pouvez lancer le test complet")
    print("   python test_ponts_bascule_api.py")

if __name__ == "__main__":
    main()
