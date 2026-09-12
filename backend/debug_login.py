#!/usr/bin/env python3
"""
Déboguer la réponse de connexion
"""
import urllib.request
import urllib.error
import json

def debug_login():
    """Déboguer la réponse de connexion"""
    print("🔍 Débogage de la connexion...")
    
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
        
        print(f"   Status: {response.status}")
        print(f"   Headers: {dict(response.headers)}")
        
        # Lire la réponse
        response_data = response.read().decode()
        print(f"   Réponse brute: {response_data}")
        
        # Essayer de parser JSON
        try:
            parsed = json.loads(response_data)
            print(f"   JSON parsé: {json.dumps(parsed, indent=2)}")
            
            # Vérifier les clés possibles
            print(f"   Clés disponibles: {list(parsed.keys())}")
            
            # Chercher un token
            token_keys = ['access_token', 'access', 'token', 'jwt', 'auth_token']
            for key in token_keys:
                if key in parsed:
                    print(f"   ✅ Token trouvé dans '{key}': {parsed[key][:20]}...")
                    return parsed[key]
            
            print(f"   ❌ Aucun token trouvé dans les clés: {token_keys}")
            
        except json.JSONDecodeError as e:
            print(f"   ❌ Erreur parsing JSON: {e}")
            
    except urllib.error.HTTPError as e:
        print(f"   ❌ Erreur HTTP: {e.code}")
        error_data = e.read().decode()
        print(f"   Données d'erreur: {error_data}")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
    
    return None

if __name__ == "__main__":
    token = debug_login()
    if token:
        print(f"\n🎉 Token obtenu: {token[:20]}...")
    else:
        print(f"\n❌ Aucun token obtenu")
