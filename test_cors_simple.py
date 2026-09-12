#!/usr/bin/env python3
"""
Script de test pour vérifier la connexion CORS entre frontend et backend
"""
import requests
import json
import time

def test_cors_connection():
    """Teste la connexion CORS entre frontend et backend"""
    
    print("Test de connexion CORS...")
    
    # URLs à tester
    backend_url = "http://localhost:8000"
    frontend_url = "http://localhost:3000"
    
    # Endpoints à tester
    endpoints = [
        "/api/v1/auth/login/",
        "/api/v1/auth/user-profile/",
        "/api/v1/permissions/user-permissions/my_permissions/"
    ]
    
    # Headers CORS simulés
    cors_headers = {
        'Origin': frontend_url,
        'Access-Control-Request-Method': 'POST',
        'Access-Control-Request-Headers': 'Content-Type,Authorization'
    }
    
    print(f"Backend: {backend_url}")
    print(f"Frontend: {frontend_url}")
    print()
    
    # Test 1: Vérifier que le backend répond
    try:
        response = requests.get(f"{backend_url}/api/v1/auth/login/", timeout=5)
        print(f"[OK] Backend accessible: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"[ERROR] Backend inaccessible: {e}")
        return False
    
    # Test 2: Vérifier les headers CORS
    for endpoint in endpoints:
        try:
            # Test OPTIONS (preflight request)
            response = requests.options(
                f"{backend_url}{endpoint}",
                headers=cors_headers,
                timeout=5
            )
            
            print(f"Testing {endpoint}")
            print(f"   Status: {response.status_code}")
            
            # Vérifier les headers CORS
            cors_headers_response = {
                'Access-Control-Allow-Origin': response.headers.get('Access-Control-Allow-Origin'),
                'Access-Control-Allow-Methods': response.headers.get('Access-Control-Allow-Methods'),
                'Access-Control-Allow-Headers': response.headers.get('Access-Control-Allow-Headers'),
                'Access-Control-Allow-Credentials': response.headers.get('Access-Control-Allow-Credentials')
            }
            
            print(f"   CORS Headers:")
            for header, value in cors_headers_response.items():
                status = "[OK]" if value else "[ERROR]"
                print(f"     {status} {header}: {value}")
            
            print()
            
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] Erreur pour {endpoint}: {e}")
            print()
    
    # Test 3: Test de connexion réelle avec POST
    try:
        test_data = {
            "username": "test",
            "password": "test"
        }
        
        response = requests.post(
            f"{backend_url}/api/v1/auth/login/",
            json=test_data,
            headers={
                'Content-Type': 'application/json',
                'Origin': frontend_url
            },
            timeout=5
        )
        
        print(f"Test POST /api/v1/auth/login/:")
        print(f"   Status: {response.status_code}")
        print(f"   CORS Origin: {response.headers.get('Access-Control-Allow-Origin')}")
        
        if response.status_code in [400, 401, 405]:  # Erreurs attendues pour des credentials invalides
            print("   [OK] CORS fonctionne (erreur attendue pour credentials invalides)")
        else:
            print(f"   [WARNING] Réponse inattendue: {response.text[:100]}")
            
    except requests.exceptions.RequestException as e:
        print(f"[ERROR] Erreur POST: {e}")
    
    print("\nRésumé:")
    print("- Si vous voyez des [OK] pour les headers CORS, la configuration est correcte")
    print("- Si vous voyez des [ERROR], il y a un problème de configuration CORS")
    print("- Les erreurs 400/401/405 sont normales pour des credentials invalides")

if __name__ == "__main__":
    test_cors_connection()
