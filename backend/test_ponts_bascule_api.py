#!/usr/bin/env python3
"""
Script de test pour l'API des Ponts Bascule
Teste toutes les fonctionnalités : CRUD, pont par défaut, mise à jour agent, etc.
"""

import requests
import json
import uuid
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8000/api"
HEADERS = {
    'Content-Type': 'application/json',
    'Accept': 'application/json'
}

def test_authentication():
    """Test de l'authentification"""
    print("🔐 Test d'authentification...")
    
    # Endpoint de connexion (à adapter selon votre configuration)
    login_url = f"{BASE_URL}/auth/login/"
    login_data = {
        "username": "admin",  # Remplacer par un utilisateur existant
        "password": "admin123"  # Remplacer par le bon mot de passe
    }
    
    try:
        response = requests.post(login_url, json=login_data, headers=HEADERS)
        if response.status_code == 200:
            token = response.json().get('access')
            if token:
                HEADERS['Authorization'] = f'Bearer {token}'
                print("✅ Authentification réussie")
                return True
            else:
                print("❌ Token non trouvé dans la réponse")
                return False
        else:
            print(f"❌ Échec de l'authentification: {response.status_code}")
            print(f"Réponse: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Erreur d'authentification: {e}")
        return False

def test_get_tenants():
    """Test de récupération des tenants"""
    print("\n🏢 Test de récupération des tenants...")
    
    try:
        response = requests.get(f"{BASE_URL}/sites/tenants/", headers=HEADERS)
        if response.status_code == 200:
            tenants = response.json()
            print(f"✅ {len(tenants)} tenants récupérés")
            if tenants:
                print(f"   Premier tenant: {tenants[0].get('name', 'N/A')} ({tenants[0].get('code', 'N/A')})")
                return tenants[0]['id']
            else:
                print("⚠️ Aucun tenant trouvé")
                return None
        else:
            print(f"❌ Échec: {response.status_code}")
            print(f"Réponse: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return None

def test_get_sites_by_tenant(tenant_id):
    """Test de récupération des sites d'un tenant"""
    print(f"\n🏗️ Test de récupération des sites pour le tenant {tenant_id}...")
    
    try:
        response = requests.get(f"{BASE_URL}/sites/", headers=HEADERS)
        if response.status_code == 200:
            all_sites = response.json()
            tenant_sites = [site for site in all_sites if str(site.get('tenant', {}).get('id')) == str(tenant_id)]
            print(f"✅ {len(tenant_sites)} sites trouvés pour ce tenant")
            if tenant_sites:
                print(f"   Premier site: {tenant_sites[0].get('name', 'N/A')} ({tenant_sites[0].get('code', 'N/A')})")
                return tenant_sites[0]['id']
            else:
                print("⚠️ Aucun site trouvé pour ce tenant")
                return None
        else:
            print(f"❌ Échec: {response.status_code}")
            print(f"Réponse: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return None

def test_create_pont_bascule(tenant_id, site_id):
    """Test de création d'un pont bascule"""
    print(f"\n⚖️ Test de création d'un pont bascule...")
    
    pont_data = {
        "name": "Pont Test API",
        "tenant_id": str(tenant_id),
        "site_id": str(site_id),
        "location": "Zone de test",
        "description": "Pont bascule créé via l'API de test",
        "is_default": True,
        "status": "active",
        "ws_url": "ws://127.0.0.1:9090/weight",
        "port": 9090,
        "scale_unit": "kg",
        "scale_precision": 2,
        "stability_threshold": "0.01",
        "reconnect_enabled": True,
        "reconnect_max_attempts": 5,
        "reconnect_delay": 1000,
        "network_ip_address": "192.168.1.100",
        "network_subnet": "255.255.255.0",
        "network_gateway": "192.168.1.1",
        "network_dns": "8.8.8.8",
        "api_key": "test-api-key-123",
        "allowed_origins": ["127.0.0.1", "localhost"],
        "require_authentication": True
    }
    
    try:
        response = requests.post(f"{BASE_URL}/ponts-bascule/", json=pont_data, headers=HEADERS)
        if response.status_code == 201:
            pont = response.json()
            print("✅ Pont bascule créé avec succès")
            print(f"   ID: {pont.get('id')}")
            print(f"   Code: {pont.get('code')}")
            print(f"   Nom: {pont.get('name')}")
            return pont
        else:
            print(f"❌ Échec de création: {response.status_code}")
            print(f"Réponse: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return None

def test_get_ponts_bascule():
    """Test de récupération de tous les ponts bascule"""
    print("\n📋 Test de récupération de tous les ponts bascule...")
    
    try:
        response = requests.get(f"{BASE_URL}/ponts-bascule/", headers=HEADERS)
        if response.status_code == 200:
            ponts = response.json()
            print(f"✅ {len(ponts)} ponts bascule récupérés")
            for pont in ponts:
                print(f"   - {pont.get('name')} ({pont.get('code')}) - {pont.get('status')}")
            return ponts
        else:
            print(f"❌ Échec: {response.status_code}")
            print(f"Réponse: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return None

def test_get_ponts_by_site(site_id):
    """Test de récupération des ponts bascule d'un site"""
    print(f"\n🏗️ Test de récupération des ponts bascule du site {site_id}...")
    
    try:
        response = requests.get(f"{BASE_URL}/ponts-bascule/by_site/?site_id={site_id}", headers=HEADERS)
        if response.status_code == 200:
            ponts = response.json()
            print(f"✅ {len(ponts)} ponts bascule trouvés pour ce site")
            for pont in ponts:
                print(f"   - {pont.get('name')} ({pont.get('code')}) - Défaut: {pont.get('is_default')}")
            return ponts
        else:
            print(f"❌ Échec: {response.status_code}")
            print(f"Réponse: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return None

def test_get_default_pont_by_site(site_id):
    """Test de récupération du pont par défaut d'un site"""
    print(f"\n⭐ Test de récupération du pont par défaut du site {site_id}...")
    
    try:
        response = requests.get(f"{BASE_URL}/ponts-bascule/default_by_site/?site_id={site_id}", headers=HEADERS)
        if response.status_code == 200:
            pont = response.json()
            print("✅ Pont par défaut récupéré")
            print(f"   Nom: {pont.get('name')}")
            print(f"   Code: {pont.get('code')}")
            print(f"   Configuration Scale Agent: {pont.get('scale_agent_config')}")
            return pont
        else:
            print(f"❌ Échec: {response.status_code}")
            print(f"Réponse: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return None

def test_update_pont_bascule(pont_id):
    """Test de mise à jour d'un pont bascule"""
    print(f"\n✏️ Test de mise à jour du pont bascule {pont_id}...")
    
    update_data = {
        "name": "Pont Test API - Modifié",
        "location": "Zone de test - Modifiée",
        "description": "Description mise à jour via l'API",
        "port": 9091,
        "scale_precision": 3
    }
    
    try:
        response = requests.patch(f"{BASE_URL}/ponts-bascule/{pont_id}/", json=update_data, headers=HEADERS)
        if response.status_code == 200:
            pont = response.json()
            print("✅ Pont bascule mis à jour avec succès")
            print(f"   Nouveau nom: {pont.get('name')}")
            print(f"   Nouveau port: {pont.get('port')}")
            return pont
        else:
            print(f"❌ Échec de mise à jour: {response.status_code}")
            print(f"Réponse: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return None

def test_set_pont_default(pont_id):
    """Test de définition d'un pont comme pont par défaut"""
    print(f"\n⭐ Test de définition du pont {pont_id} comme pont par défaut...")
    
    try:
        response = requests.post(f"{BASE_URL}/ponts-bascule/{pont_id}/set_default/", headers=HEADERS)
        if response.status_code == 200:
            result = response.json()
            print("✅ Pont défini comme pont par défaut")
            print(f"   Message: {result.get('message')}")
            return True
        else:
            print(f"❌ Échec: {response.status_code}")
            print(f"Réponse: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

def test_update_agent_info(pont_id):
    """Test de mise à jour des informations de l'agent local"""
    print(f"\n🤖 Test de mise à jour des informations de l'agent local...")
    
    agent_data = {
        "networkInfo": {
            "localIp": "192.168.1.150",
            "macAddress": "00:1B:44:11:3A:B7",
            "hostname": "SCALE-AGENT-TEST",
            "osInfo": "Ubuntu 22.04 LTS"
        },
        "connectionStatus": {
            "websocketConnected": True,
            "lastConnection": datetime.now().isoformat() + "Z",
            "uptime": 3600
        },
        "scaleStatus": {
            "connected": True,
            "lastReading": 1250.50,
            "unit": "kg",
            "stability": True
        },
        "timestamp": datetime.now().isoformat() + "Z",
        "agentVersion": "1.0.0"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/ponts-bascule/{pont_id}/update_agent_info/", json=agent_data, headers=HEADERS)
        if response.status_code == 200:
            result = response.json()
            print("✅ Informations de l'agent mises à jour")
            print(f"   Message: {result.get('message')}")
            return True
        else:
            print(f"❌ Échec: {response.status_code}")
            print(f"Réponse: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

def test_delete_pont_bascule(pont_id):
    """Test de suppression d'un pont bascule"""
    print(f"\n🗑️ Test de suppression du pont bascule {pont_id}...")
    
    try:
        response = requests.delete(f"{BASE_URL}/ponts-bascule/{pont_id}/", headers=HEADERS)
        if response.status_code == 204:
            print("✅ Pont bascule supprimé avec succès")
            return True
        else:
            print(f"❌ Échec de suppression: {response.status_code}")
            print(f"Réponse: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

def main():
    """Fonction principale de test"""
    print("🚀 Démarrage des tests de l'API des Ponts Bascule")
    print("=" * 60)
    
    # Test d'authentification
    if not test_authentication():
        print("❌ Impossible de continuer sans authentification")
        return
    
    # Test de récupération des tenants
    tenant_id = test_get_tenants()
    if not tenant_id:
        print("❌ Impossible de continuer sans tenant")
        return
    
    # Test de récupération des sites
    site_id = test_get_sites_by_tenant(tenant_id)
    if not site_id:
        print("❌ Impossible de continuer sans site")
        return
    
    # Test de création d'un pont bascule
    pont = test_create_pont_bascule(tenant_id, site_id)
    if not pont:
        print("❌ Impossible de continuer sans pont bascule")
        return
    
    pont_id = pont['id']
    
    # Tests de récupération
    test_get_ponts_bascule()
    test_get_ponts_by_site(site_id)
    test_get_default_pont_by_site(site_id)
    
    # Tests de modification
    test_update_pont_bascule(pont_id)
    test_set_pont_default(pont_id)
    test_update_agent_info(pont_id)
    
    # Test de suppression
    test_delete_pont_bascule(pont_id)
    
    print("\n" + "=" * 60)
    print("🎉 Tests terminés !")
    print("Vérifiez les résultats ci-dessus pour confirmer le bon fonctionnement.")

if __name__ == "__main__":
    main()
