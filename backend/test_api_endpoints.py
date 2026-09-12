#!/usr/bin/env python3
"""
Script de test pour vérifier l'état des endpoints de l'API
"""
import requests
import json
from urllib.parse import urljoin

# Configuration
BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/v1"

def test_endpoint(url, method="GET", data=None, headers=None):
    """Tester un endpoint spécifique"""
    try:
        if method == "GET":
            response = requests.get(url, headers=headers, timeout=10)
        elif method == "POST":
            response = requests.post(url, json=data, headers=headers, timeout=10)
        else:
            print(f"❌ Méthode {method} non supportée")
            return False
            
        print(f"🔍 {method} {url}")
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            print(f"   ✅ Succès")
            try:
                print(f"   📄 Réponse: {json.dumps(response.json(), indent=2)[:200]}...")
            except:
                print(f"   📄 Réponse: {response.text[:200]}...")
        elif response.status_code == 404:
            print(f"   ❌ Endpoint non trouvé")
        elif response.status_code == 500:
            print(f"   💥 Erreur serveur")
            print(f"   📄 Erreur: {response.text[:200]}...")
        else:
            print(f"   ⚠️  Status inattendu: {response.status_code}")
            
        return response.status_code == 200
        
    except requests.exceptions.ConnectionError:
        print(f"❌ Impossible de se connecter à {url}")
        return False
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")
        return False

def main():
    """Test principal des endpoints"""
    print("🚀 Test des endpoints de l'API Administration")
    print("=" * 50)
    
    # Headers de base
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    
    # Test 1: Health check
    print("\n1️⃣ Test du health check")
    test_endpoint(f"{BASE_URL}/health/")
    
    # Test 2: API health
    print("\n2️⃣ Test de l'API health")
    test_endpoint(f"{API_BASE}/health/")
    
    # Test 3: Endpoint des rôles
    print("\n3️⃣ Test de l'endpoint des rôles")
    test_endpoint(f"{API_BASE}/auth/roles/")
    
    # Test 4: Endpoint des utilisateurs
    print("\n4️⃣ Test de l'endpoint des utilisateurs")
    test_endpoint(f"{API_BASE}/auth/users/")
    
    # Test 5: Endpoint d'assignation (POST)
    print("\n5️⃣ Test de l'endpoint d'assignation")
    test_data = {
        "site_id": 1,
        "role_id": "1",
        "session_type": "PERMANENTE"
    }
    test_endpoint(
        f"{API_BASE}/auth/users/1/assign-site/",
        method="POST",
        data=test_data,
        headers=headers
    )
    
    # Test 6: Endpoint des assignations (GET)
    print("\n6️⃣ Test de l'endpoint des assignations")
    test_endpoint(f"{API_BASE}/auth/users/1/assignments/")
    
    print("\n" + "=" * 50)
    print("🏁 Tests terminés")

if __name__ == "__main__":
    main()
