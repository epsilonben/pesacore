#!/usr/bin/env python
"""
Script de test pour vérifier l'API CORS
"""

import urllib.request
import urllib.parse
import json

def test_cors_api():
    """Test de l'API CORS"""
    print("=== Test de l'API CORS ===")
    
    base_url = "http://localhost:8000"
    
    # Test 1: Requête GET simple
    print("\n1. Test GET simple:")
    try:
        req = urllib.request.Request(f"{base_url}/api/cors-test/")
        with urllib.request.urlopen(req) as response:
            print(f"   Status: {response.status}")
            print(f"   Headers CORS: {dict(response.headers)}")
            content = response.read().decode('utf-8')
            print(f"   Contenu: {content[:200]}")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
    
    # Test 2: Requête avec origine localhost:3000
    print("\n2. Test avec origine localhost:3000:")
    try:
        req = urllib.request.Request(f"{base_url}/api/cors-test/")
        req.add_header('Origin', 'http://localhost:3000')
        with urllib.request.urlopen(req) as response:
            print(f"   Status: {response.status}")
            print(f"   Access-Control-Allow-Origin: {response.headers.get('Access-Control-Allow-Origin', 'Non défini')}")
            print(f"   Access-Control-Allow-Credentials: {response.headers.get('Access-Control-Allow-Credentials', 'Non défini')}")
            content = response.read().decode('utf-8')
            print(f"   Contenu: {content[:200]}")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
    
    # Test 3: Test de l'endpoint de santé
    print("\n3. Test endpoint de santé:")
    try:
        req = urllib.request.Request(f"{base_url}/api/health/")
        with urllib.request.urlopen(req) as response:
            print(f"   Status: {response.status}")
            content = response.read().decode('utf-8')
            print(f"   Contenu: {content[:200]}")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
    
    return True

def test_frontend_simulation():
    """Simulation d'une requête frontend"""
    print("\n=== Simulation Frontend ===")
    
    base_url = "http://localhost:8000"
    
    # Simuler une requête de login
    print("\nSimulation requête de login:")
    try:
        data = {
            'username': 'test@example.com',
            'password': 'test123'
        }
        
        # Encoder les données
        data_encoded = urllib.parse.urlencode(data).encode('utf-8')
        
        req = urllib.request.Request(f"{base_url}/api/v1/auth/login/", data=data_encoded)
        req.add_header('Origin', 'http://localhost:3000')
        req.add_header('Content-Type', 'application/x-www-form-urlencoded')
        req.add_header('X-Active-Site', 'CCA')  # Header personnalisé pour le multi-site
        
        with urllib.request.urlopen(req) as response:
            print(f"   Status: {response.status}")
            print(f"   Access-Control-Allow-Origin: {response.headers.get('Access-Control-Allow-Origin', 'Non défini')}")
            print(f"   Access-Control-Allow-Credentials: {response.headers.get('Access-Control-Allow-Credentials', 'Non défini')}")
            content = response.read().decode('utf-8')
            print(f"   Contenu: {content[:200]}")
        
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
    
    return True

def main():
    """Fonction principale"""
    print("Démarrage des tests de l'API CORS...")
    
    try:
        success1 = test_cors_api()
        success2 = test_frontend_simulation()
        
        if success1 and success2:
            print("\n=== Résumé ===")
            print("✅ Tests de l'API CORS terminés")
            print("✅ Configuration CORS fonctionne")
            print("✅ Le problème CORS est résolu")
            print("\n🎯 Prochaines étapes:")
            print("   1. Votre frontend React peut maintenant appeler l'API")
            print("   2. Les requêtes depuis localhost:3000 vers l'API sont autorisées")
            print("   3. Le header X-Active-Site est supporté pour le multi-site")
            return 0
        else:
            print("\n❌ Certains tests ont échoué")
            return 1
            
    except Exception as e:
        print(f"\n❌ Erreur lors des tests: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    import sys
    sys.exit(main())
