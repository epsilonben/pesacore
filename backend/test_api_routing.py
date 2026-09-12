#!/usr/bin/env python3
"""
Script de test pour vérifier le routage de l'API.
"""
import requests
import json

def test_api_routing():
    """Tester le routage de l'API via Nginx."""
    print("=== Test du routage de l'API ===")
    
    # Test de l'endpoint des produits
    try:
        response = requests.get('http://localhost/api/v1/weighing/api/produits/')
        print(f"Status: {response.status_code}")
        
        if response.status_code == 401:
            print("✅ Routage API fonctionne - Endpoint trouvé (authentification requise)")
        elif response.status_code == 404:
            print("❌ Endpoint non trouvé - Problème de routage")
        else:
            print(f"⚠️ Status inattendu: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Impossible de se connecter - Vérifiez que Nginx est démarré")
    except Exception as e:
        print(f"❌ Erreur: {e}")

def test_backend_direct():
    """Tester l'accès direct au backend."""
    print("\n=== Test d'accès direct au backend ===")
    
    try:
        response = requests.get('http://localhost:8000/api/v1/weighing/api/produits/')
        print(f"Status: {response.status_code}")
        
        if response.status_code == 401:
            print("✅ Backend accessible directement")
        else:
            print(f"⚠️ Status inattendu: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Impossible de se connecter au backend")
    except Exception as e:
        print(f"❌ Erreur: {e}")

if __name__ == '__main__':
    print("Démarrage des tests de routage API...")
    
    test_api_routing()
    test_backend_direct()
    
    print("\n=== Tests terminés ===")
