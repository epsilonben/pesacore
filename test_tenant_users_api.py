#!/usr/bin/env python3
"""
Script de test pour vérifier les endpoints tenant-users
"""
import requests
import json
import sys

def test_endpoints():
    base_url = "http://localhost:8000/api/v1/platform"
    
    print("🧪 Test des endpoints tenant-users...")
    
    # Test 1: Endpoint principal tenant-users
    print("\n1. Test de l'endpoint principal tenant-users...")
    try:
        response = requests.get(f"{base_url}/tenant-users/")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ Endpoint principal accessible")
        else:
            print(f"   ❌ Erreur: {response.text}")
    except Exception as e:
        print(f"   ❌ Erreur de connexion: {e}")
    
    # Test 2: Endpoint available-users
    print("\n2. Test de l'endpoint available-users...")
    try:
        response = requests.get(f"{base_url}/tenant-users/available-users/?tenant_id=1")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ Endpoint available-users accessible")
            data = response.json()
            print(f"   📊 Données reçues: {json.dumps(data, indent=2)}")
        else:
            print(f"   ❌ Erreur: {response.text}")
    except Exception as e:
        print(f"   ❌ Erreur de connexion: {e}")
    
    # Test 3: Endpoint tenant-users/{id}
    print("\n3. Test de l'endpoint tenant-users/{id}...")
    try:
        response = requests.get(f"{base_url}/tenant-users/tenant-users/1/")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ Endpoint tenant-users/{id} accessible")
        else:
            print(f"   ❌ Erreur: {response.text}")
    except Exception as e:
        print(f"   ❌ Erreur de connexion: {e}")
    
    # Test 4: Health check
    print("\n4. Test du health check...")
    try:
        response = requests.get(f"{base_url}/health/")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ Health check accessible")
        else:
            print(f"   ❌ Erreur: {response.text}")
    except Exception as e:
        print(f"   ❌ Erreur de connexion: {e}")

if __name__ == "__main__":
    test_endpoints()
