#!/usr/bin/env python3
"""
Script de test pour vérifier l'endpoint tickets
"""
import requests
import json

def test_tickets_endpoint():
    base_url = "http://localhost:8000"
    
    # Test sans authentification (devrait retourner 401)
    print("=== Test sans authentification ===")
    try:
        response = requests.get(f"{base_url}/api/v1/weighing/api/pesees/tickets/")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"Erreur: {e}")
    
    print("\n=== Test avec authentification (si vous avez un token) ===")
    # Vous pouvez ajouter un token ici pour tester
    token = "YOUR_TOKEN_HERE"  # Remplacez par un vrai token
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{base_url}/api/v1/weighing/api/pesees/tickets/", headers=headers)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"Erreur: {e}")
    
    print("\n=== Test des URLs disponibles ===")
    # Test d'autres endpoints pour voir la structure
    endpoints_to_test = [
        "/api/v1/weighing/api/pesees/",
        "/api/v1/weighing/api/pesees/statistiques/",
        "/api/v1/weighing/api/pesees/en_cours/",
    ]
    
    for endpoint in endpoints_to_test:
        try:
            response = requests.get(f"{base_url}{endpoint}")
            print(f"{endpoint}: {response.status_code}")
        except Exception as e:
            print(f"{endpoint}: Erreur - {e}")

if __name__ == "__main__":
    test_tickets_endpoint()
