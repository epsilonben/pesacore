#!/usr/bin/env python3
"""
Test de l'API PbSettings avec authentification
"""
import requests
import json

def test_settings_with_auth():
    base_url = "http://localhost:8000/api/v1"
    
    print("🔐 Test de l'API PbSettings avec authentification")
    print("=" * 60)
    
    # Étape 1: Se connecter pour obtenir un token
    print("1. Authentification...")
    try:
        # Essayons différents utilisateurs et mots de passe
        login_attempts = [
            {"username": "admin", "password": "admin"},
            {"username": "admin", "password": "admin123"},
            {"username": "epsilonben", "password": "admin"},
            {"username": "epsilonben", "password": "admin123"},
            {"username": "testadmin", "password": "admin123"},
        ]
        
        token = None
        for attempt in login_attempts:
            print(f"   🔐 Tentative avec {attempt['username']}...")
            response = requests.post(
                f"{base_url}/auth/login/",
                json=attempt,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            if response.status_code == 200:
                auth_data = response.json()
                # L'API retourne le token dans data.access_token
                token = auth_data.get('data', {}).get('access_token')
                if token:
                    print(f"   ✅ Authentification réussie avec {attempt['username']}")
                    print(f"   🔑 Token obtenu: {token[:20]}...")
                    break
                else:
                    print(f"   ❌ Token non trouvé dans la réponse: {auth_data}")
            else:
                print(f"   ❌ Échec avec {attempt['username']}: {response.status_code}")
                print(f"   📝 Réponse: {response.text[:100]}...")
        
        if not token:
            print("   ❌ Toutes les tentatives d'authentification ont échoué")
            return
            
    except Exception as e:
        print(f"   ❌ Erreur d'authentification: {e}")
        return
    
    # Headers avec authentification
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {token}'
    }
    
    # Étape 2: Test de l'endpoint settings de base
    print("\n2. Test de l'endpoint settings de base...")
    try:
        response = requests.get(f"{base_url}/settings/settings/", headers=headers, timeout=10)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ Endpoint settings accessible")
            data = response.json()
            print(f"   📊 Nombre de paramètres: {len(data.get('results', data))}")
        else:
            print(f"   ❌ Erreur {response.status_code}: {response.text[:200]}...")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
    
    # Étape 3: Test de création d'un paramètre
    print("\n3. Test de création d'un paramètre...")
    try:
        test_data = {
            "setting_name": "test_param",
            "setting_value": '{"test": "value", "number": 42}',  # JSON en string
            "autoload": True
        }
        
        response = requests.post(
            f"{base_url}/settings/settings/",
            json=test_data,
            headers=headers,
            timeout=10
        )
        
        print(f"   Status: {response.status_code}")
        if response.status_code in [200, 201]:
            print("   ✅ Création de paramètre réussie")
            data = response.json()
            print(f"   📝 Paramètre créé: {data.get('setting_name', 'N/A')}")
            print(f"   📊 Valeur: {data.get('setting_value', 'N/A')}")
        else:
            print(f"   ❌ Erreur {response.status_code}: {response.text[:200]}...")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
    
    # Étape 4: Test de l'endpoint bulk-save
    print("\n4. Test de l'endpoint bulk-save...")
    try:
        bulk_data = {
            "settings": {
                "general": {
                    "company_name": "Test Company",
                    "website": "https://test.com",
                    "language": "fr",
                    "timezone": "Africa/Abidjan",
                    "currency": "XOF"
                },
                "security": {
                    "two_factor_auth": True,
                    "multiple_sessions": False,
                    "password_min_length": 8,
                    "password_expiration_days": 90
                }
            }
        }
        
        response = requests.post(
            f"{base_url}/settings/settings/bulk_save/",  # Utiliser underscore au lieu de tiret
            json=bulk_data,
            headers=headers,
            timeout=10
        )
        
        print(f"   Status: {response.status_code}")
        if response.status_code in [200, 201]:
            print("   ✅ Endpoint bulk-save fonctionne")
            result = response.json()
            print(f"   📝 Message: {result.get('message', 'N/A')}")
            print(f"   📊 Paramètres sauvegardés: {len(result.get('results', []))}")
        else:
            print(f"   ❌ Erreur {response.status_code}: {response.text[:200]}...")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
    
    # Étape 5: Test de récupération d'un paramètre spécifique
    print("\n5. Test de récupération d'un paramètre spécifique...")
    try:
        response = requests.get(f"{base_url}/settings/settings/general/", headers=headers, timeout=10)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ Récupération réussie")
            data = response.json()
            print(f"   📝 Paramètre: {data.get('setting_name', 'N/A')}")
            print(f"   📊 Valeur: {data.get('setting_value', 'N/A')}")
        elif response.status_code == 404:
            print("   ⚠️  Paramètre 'general' n'existe pas encore")
        else:
            print(f"   ❌ Erreur {response.status_code}: {response.text[:200]}...")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 Tests terminés !")
    print("💡 Si tous les tests passent, l'API est prête à être utilisée dans l'interface web.")

if __name__ == "__main__":
    test_settings_with_auth()
