#!/usr/bin/env python
"""
Script de test pour les nouveaux endpoints de rapports de stock avec Docker.
"""
import requests
import json
from datetime import datetime, timedelta
import time

def test_stock_endpoints():
    """Test les nouveaux endpoints de stock avec Docker."""
    print("🧪 Test des endpoints de rapports de stock (Docker)")
    print("=" * 60)
    
    base_url = "http://localhost:8000/api/v1/weighing/api"
    
    # Attendre que le serveur soit prêt
    print("⏳ Attente du serveur Docker...")
    max_retries = 30
    for i in range(max_retries):
        try:
            response = requests.get(f"{base_url}/stocks/", timeout=5)
            if response.status_code in [200, 401]:  # 401 = pas d'auth, mais serveur répond
                print("✅ Serveur Docker prêt!")
                break
        except requests.exceptions.RequestException:
            if i < max_retries - 1:
                print(f"   Tentative {i+1}/{max_retries}...")
                time.sleep(2)
            else:
                print("❌ Serveur Docker non accessible")
                return False
    
    # 1. Test du rapport mensuel
    print("\n📅 Test du rapport mensuel...")
    try:
        response = requests.get(f"{base_url}/stocks/rapport-mensuel/?annee=2025")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Rapport mensuel: {data.get('message', 'Succès')}")
            if 'data' in data:
                print(f"   - Période: {data['data']['periode']}")
                print(f"   - Nombre de produits: {data['data']['nombre_produits']}")
        else:
            print(f"❌ Erreur rapport mensuel: {response.text}")
    except Exception as e:
        print(f"❌ Erreur rapport mensuel: {e}")
    
    # 2. Test des mouvements quotidiens
    print("\n📊 Test des mouvements quotidiens...")
    try:
        date_debut = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        date_fin = datetime.now().strftime('%Y-%m-%d')
        
        response = requests.get(
            f"{base_url}/mouvements-stock/quotidiens/",
            params={'date_debut': date_debut, 'date_fin': date_fin}
        )
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Mouvements quotidiens: {data.get('message', 'Succès')}")
            if 'data' in data:
                print(f"   - Période: {data['data']['periode']}")
                print(f"   - Nombre de jours: {data['data']['periode']['nombre_jours']}")
        else:
            print(f"❌ Erreur mouvements quotidiens: {response.text}")
    except Exception as e:
        print(f"❌ Erreur mouvements quotidiens: {e}")
    
    # 3. Test des enregistrements détaillés
    print("\n📋 Test des enregistrements détaillés...")
    try:
        date_debut = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        date_fin = datetime.now().strftime('%Y-%m-%d')
        
        response = requests.get(
            f"{base_url}/mouvements-stock/detaille/",
            params={'date_debut': date_debut, 'date_fin': date_fin}
        )
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Enregistrements détaillés: {data.get('message', 'Succès')}")
            if 'data' in data:
                print(f"   - Période: {data['data']['periode']}")
                print(f"   - Nombre de mouvements: {data['data']['periode']['nombre_mouvements']}")
        else:
            print(f"❌ Erreur enregistrements détaillés: {response.text}")
    except Exception as e:
        print(f"❌ Erreur enregistrements détaillés: {e}")
    
    # 4. Test du statut de génération
    print("\n📊 Test du statut de génération...")
    try:
        response = requests.get(f"{base_url}/stocks/generation-status/")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Statut de génération: {data.get('message', 'Succès')}")
            if 'data' in data:
                print(f"   - Pesées complètes: {data['data']['pesees_completes']}")
                print(f"   - Stocks existants: {data['data']['stocks_existants']}")
                print(f"   - Mouvements existants: {data['data']['mouvements_existants']}")
        else:
            print(f"❌ Erreur statut de génération: {response.text}")
    except Exception as e:
        print(f"❌ Erreur statut de génération: {e}")
    
    # 5. Test de génération de stocks
    print("\n🚀 Test de génération de stocks...")
    try:
        response = requests.post(
            f"{base_url}/stocks/generate-from-pesees/",
            json={'dry_run': True}
        )
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Génération de stocks: {data.get('message', 'Succès')}")
            if 'data' in data and 'statistics' in data['data']:
                stats = data['data']['statistics']
                print(f"   - Stocks créés: {stats.get('stocks_created', 0)}")
                print(f"   - Mouvements créés: {stats.get('mouvements_created', 0)}")
        else:
            print(f"❌ Erreur génération de stocks: {response.text}")
    except Exception as e:
        print(f"❌ Erreur génération de stocks: {e}")
    
    print("\n🎉 Tests terminés!")

if __name__ == '__main__':
    test_stock_endpoints()
