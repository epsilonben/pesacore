#!/usr/bin/env python3
"""
Script de diagnostic pour l'erreur 500 sur l'API PbSettings
"""
import requests
import json
import time

def diagnose_500_error():
    print("🔍 Diagnostic de l'erreur 500 - API PbSettings")
    print("=" * 60)
    
    # Test 1: Vérifier que le serveur répond
    print("1. Test de connectivité du serveur...")
    try:
        response = requests.get("http://localhost:8000/health/", timeout=10)
        print(f"   ✅ Serveur accessible (Status: {response.status_code})")
        if response.status_code == 200:
            print(f"   📝 Réponse: {response.text[:100]}...")
    except Exception as e:
        print(f"   ❌ Serveur non accessible: {e}")
        print("   💡 Vérifiez que Docker est démarré: docker-compose up -d")
        return
    
    # Test 2: Vérifier l'endpoint settings de base
    print("\n2. Test de l'endpoint settings de base...")
    try:
        response = requests.get("http://localhost:8000/api/v1/settings/settings/", timeout=10)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ Endpoint settings accessible")
            data = response.json()
            print(f"   📊 Nombre de paramètres: {len(data.get('results', data))}")
        else:
            print(f"   ❌ Erreur {response.status_code}: {response.text[:200]}...")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
    
    # Test 3: Test spécifique de l'endpoint qui cause l'erreur 500
    print("\n3. Test de l'endpoint spécifique qui cause l'erreur 500...")
    try:
        response = requests.get("http://localhost:8000/api/v1/settings/settings/general/", timeout=10)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ Endpoint general accessible")
            data = response.json()
            print(f"   📝 Données: {data}")
        elif response.status_code == 404:
            print("   ⚠️  Paramètre 'general' n'existe pas encore (normal)")
        else:
            print(f"   ❌ Erreur {response.status_code}")
            print(f"   📝 Réponse: {response.text[:300]}...")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
    
    # Test 4: Vérifier les logs du serveur (simulation)
    print("\n4. Vérification des logs du serveur...")
    print("   💡 Pour voir les logs: docker-compose logs web")
    print("   💡 Pour voir les logs en temps réel: docker-compose logs -f web")
    
    # Test 5: Vérifier les migrations
    print("\n5. Vérification des migrations...")
    print("   💡 Pour appliquer les migrations: ./backend/run_migrations.sh")
    print("   💡 Pour vérifier les migrations: docker-compose exec web python manage.py showmigrations settings")
    
    # Test 6: Test de création d'un paramètre
    print("\n6. Test de création d'un paramètre...")
    try:
        test_data = {
            "setting_name": "test_param",
            "setting_value": '{"test": "value"}',
            "autoload": True
        }
        
        response = requests.post(
            "http://localhost:8000/api/v1/settings/settings/",
            json=test_data,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        print(f"   Status: {response.status_code}")
        if response.status_code in [200, 201]:
            print("   ✅ Création de paramètre réussie")
            data = response.json()
            print(f"   📝 Paramètre créé: {data.get('setting_name', 'N/A')}")
        else:
            print(f"   ❌ Erreur {response.status_code}: {response.text[:200]}...")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
    
    print("\n" + "=" * 60)
    print("🎯 Solutions possibles:")
    print("1. Appliquer les migrations: ./backend/run_migrations.sh")
    print("2. Redémarrer le serveur: docker-compose restart web")
    print("3. Vérifier les logs: docker-compose logs web")
    print("4. Vérifier la configuration Django")

if __name__ == "__main__":
    diagnose_500_error()
