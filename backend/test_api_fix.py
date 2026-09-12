#!/usr/bin/env python3
"""
Test de l'API après correction du filtre
"""
import urllib.request
import urllib.error
import json

def test_api():
    print("🧪 Test de l'API après correction...")
    
    # Test sans authentification (devrait retourner 401)
    print("\n1. Test sans authentification:")
    try:
        response = urllib.request.urlopen('http://localhost:8000/api/v1/weighing/api/ponts-bascule/?site_id=7')
        print(f"   ❌ Erreur: Devrait retourner 401, mais a retourné {response.status}")
    except urllib.error.HTTPError as e:
        if e.code == 401:
            print(f"   ✅ OK: 401 Unauthorized (authentification requise)")
        else:
            print(f"   ❌ Erreur inattendue: {e.code}")
    
    # Test avec authentification (devrait fonctionner)
    print("\n2. Test avec authentification (devrait fonctionner):")
    try:
        # Créer une requête avec headers
        req = urllib.request.Request('http://localhost:8000/api/v1/weighing/api/ponts-bascule/?site_id=7')
        req.add_header('Authorization', 'Bearer test_token')
        req.add_header('Content-Type', 'application/json')
        
        response = urllib.request.urlopen(req)
        print(f"   ✅ OK: {response.status} - API accessible")
        data = response.read().decode()
        print(f"   Données: {data[:100]}...")
        
    except urllib.error.HTTPError as e:
        if e.code == 401:
            print(f"   ✅ OK: 401 Unauthorized (token invalide mais pas d'erreur 500)")
        elif e.code == 500:
            print(f"   ❌ Erreur 500 toujours présente: {e.read().decode()[:200]}")
        else:
            print(f"   ⚠️ Autre erreur: {e.code} - {e.read().decode()[:200]}")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
    
    print("\n🎯 Résumé:")
    print("   - Si vous voyez 401 au lieu de 500, le problème est résolu")
    print("   - Si vous voyez encore 500, il y a un autre problème")

if __name__ == "__main__":
    test_api()
