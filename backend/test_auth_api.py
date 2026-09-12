#!/usr/bin/env python3
"""
Test complet de l'API avec authentification
"""
import urllib.request
import urllib.error
import json

def login():
    """Se connecter pour obtenir un token"""
    print("🔐 Tentative de connexion...")
    
    try:
        # Données de connexion
        data = json.dumps({
            'username': 'admin',
            'password': 'admin123'
        }).encode('utf-8')
        
        # Créer la requête
        req = urllib.request.Request('http://localhost:8000/api/v1/auth/login/')
        req.add_header('Content-Type', 'application/json')
        req.data = data
        
        # Envoyer la requête
        response = urllib.request.urlopen(req)
        
        if response.status == 200:
            data = json.loads(response.read().decode())
            # Le token est dans data.data.access_token
            if 'data' in data and 'access_token' in data['data']:
                token = data['data']['access_token']
                print(f"   ✅ Connexion réussie ! Token obtenu")
                return token
            else:
                print(f"   ❌ Pas de token dans la réponse")
                print(f"   Structure: {json.dumps(data, indent=2)}")
                return None
        else:
            print(f"   ❌ Erreur de connexion: {response.status}")
            return None
            
    except urllib.error.HTTPError as e:
        print(f"   ❌ Erreur HTTP: {e.code} - {e.read().decode()[:200]}")
        return None
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
        return None

def test_api_with_token(token):
    """Tester l'API avec le token"""
    print(f"\n🧪 Test de l'API avec token...")
    
    try:
        # Créer la requête
        req = urllib.request.Request('http://localhost:8000/api/v1/weighing/api/ponts-bascule/?site_id=7')
        req.add_header('Authorization', f'Bearer {token}')
        req.add_header('Content-Type', 'application/json')
        
        # Envoyer la requête
        response = urllib.request.urlopen(req)
        
        if response.status == 200:
            data = response.read().decode()
            result = json.loads(data)
            print(f"   ✅ API accessible ! Status: {response.status}")
            print(f"   📊 Données reçues: {len(result)} ponts bascule")
            if result:
                print(f"   📋 Premier pont: {result[0].get('name', 'N/A')}")
        else:
            print(f"   ❌ Erreur API: {response.status}")
            
    except urllib.error.HTTPError as e:
        if e.code == 401:
            print(f"   ❌ Token invalide ou expiré: {e.code}")
        elif e.code == 500:
            print(f"   ❌ Erreur 500 toujours présente: {e.read().decode()[:200]}")
        else:
            print(f"   ❌ Autre erreur: {e.code} - {e.read().decode()[:200]}")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")

def main():
    print("🚀 Test complet de l'API Ponts Bascule")
    print("=" * 50)
    
    # Étape 1: Connexion
    token = login()
    
    if not token:
        print("\n❌ Impossible de se connecter. Arrêt du test.")
        return
    
    # Étape 2: Test de l'API
    test_api_with_token(token)
    
    print("\n🎯 Résumé:")
    print("   - Si vous voyez 'API accessible !', tout fonctionne")
    print("   - Si vous voyez encore 500, il y a un autre problème")

if __name__ == "__main__":
    main()
