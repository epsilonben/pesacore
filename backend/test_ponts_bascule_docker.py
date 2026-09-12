#!/usr/bin/env python3
"""
Test simple des endpoints des Ponts Bascule depuis le conteneur Docker
"""

import urllib.request
import urllib.error
import json

def test_endpoint(url, description):
    """Test un endpoint et affiche le résultat"""
    print(f"\n🔍 Test: {description}")
    print(f"   URL: {url}")
    
    try:
        response = urllib.request.urlopen(url)
        print(f"   ✅ Status: {response.status}")
        print(f"   ✅ Réponse: {response.read().decode()[:100]}...")
        return True
    except urllib.error.HTTPError as e:
        if e.code in [401, 403]:
            print(f"   ✅ Status: {e.code} (Authentification requise - Normal)")
            return True
        else:
            print(f"   ❌ Status: {e.code}")
            print(f"   ❌ Erreur: {e.read().decode()[:100]}...")
            return False
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
        return False

def main():
    """Fonction principale"""
    print("🚀 Test des endpoints des Ponts Bascule")
    print("=" * 60)
    
    base_url = "http://localhost:8000"
    
    # Tests des endpoints principaux
    endpoints = [
        (f"{base_url}/api/v1/weighing/api/ponts-bascule/", "Liste des ponts bascule"),
        (f"{base_url}/api/v1/sites/", "Liste des sites"),
        (f"{base_url}/api/v1/sites/tenants/", "Liste des tenants"),
        (f"{base_url}/api/v1/weighing/api/pesées/", "Liste des pesées"),
        (f"{base_url}/api/v1/weighing/api/camions/", "Liste des camions"),
    ]
    
    results = []
    for url, description in endpoints:
        result = test_endpoint(url, description)
        results.append(result)
    
    # Résumé
    print("\n" + "=" * 60)
    print("📊 Résumé des tests:")
    successful = sum(results)
    total = len(results)
    print(f"   ✅ Succès: {successful}/{total}")
    print(f"   ❌ Échecs: {total - successful}/{total}")
    
    if successful == total:
        print("\n🎉 Tous les endpoints sont accessibles !")
        print("   L'API des ponts bascule est fonctionnelle.")
    else:
        print("\n⚠️ Certains endpoints ont des problèmes.")
        print("   Vérifiez la configuration des URLs.")

if __name__ == "__main__":
    main()
