#!/usr/bin/env python
"""
Script de test avec le vrai fichier retour d'agent
"""
import os
import sys
import django
import json
from pathlib import Path

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.dev')
sys.path.insert(0, str(Path(__file__).parent / 'src'))

# Initialiser Django
django.setup()

from pont_bascule.models import PontBascule
from pont_bascule.serializers import ScaleAgentReturnSerializer

def test_real_agent_return():
    """Teste le traitement du vrai fichier retour d'agent"""
    
    print("🧪 Test avec le vrai fichier retour d'agent")
    print("=" * 60)
    
    # Données du vrai fichier retour
    agent_data = {
        "version": "1.0.0",
        "metadata": {
            "generated_at": "2025-08-28T14:55:03.669571Z",
            "pont_bascule_id": "8cbe8945-d91b-4049-8eea-2e10b0a45ef1",
            "site_id": 2,
            "tenant_id": 1,
            "installation_completed": True
        },
        "configuration": {
            "pontBasculeId": "8cbe8945-d91b-4049-8eea-2e10b0a45ef1",
            "pontBasculeName": "Pont principal Pesacore",
            "pontBasculeCode": "941164",
            "tenantId": 1,
            "tenantName": "Pesacore",
            "tenantCode": "PESACORE",
            "siteId": 2,
            "siteName": "Site Pesacore Abidjan",
            "siteCode": "PESACORE_ABJ",
            "wsUrl": "ws://127.0.0.1:9090/weigh/stream",
            "port": 9090,
            "network": {
                "ipAddress": "127.0.0.1",
                "macAddress": "N/A",
                "hostname": "LLV_DG_AICG02"
            },
            "security": {
                "apiKey": "NLXCp0aQjOeymWDMD7noA2SaMOhtYKpd",
                "requireAuthentication": True
            },
            "system": {
                "status": "installed",
                "platform": "Windows"
            }
        },
        "agentEndpoints": {
            "health": "http://127.0.0.1:9090/health",
            "weighRead": "http://127.0.0.1:9090/weigh/read",
            "weighStream": "ws://127.0.0.1:9090/weigh/stream"
        },
        "serviceInfo": {
            "serviceName": "ScaleAgentPesacore",
            "status": "ready_for_installation",
            "port": 9090
        }
    }
    
    print(f"✅ Données du vrai fichier retour chargées")
    print(f"📊 Structure: {list(agent_data.keys())}")
    
    # Récupérer le pont bascule par ID
    try:
        pont_id = "8cbe8945-d91b-4049-8eea-2e10b0a45ef1"
        pont = PontBascule.objects.get(id=pont_id)
        
        print(f"🏗️ Pont sélectionné: {pont.name} (ID: {pont.id})")
        print(f"📊 Avant traitement:")
        print(f"   Nom: {pont.name}")
        print(f"   Code: {pont.code}")
        print(f"   IP locale: {pont.agent_local_ip}")
        print(f"   MAC: {pont.agent_mac_address}")
        print(f"   Hostname: {pont.agent_hostname}")
        print(f"   Platform: {pont.agent_platform}")
        print(f"   Version: {pont.agent_version}")
        print(f"   Statut installation: {pont.agent_installation_status}")
        print(f"   Statut réseau: {pont.agent_network_status}")
        print(f"   Statut service: {pont.agent_service_status}")
        print(f"   URL WebSocket: {pont.ws_url}")
        print(f"   Port: {pont.port}")
        print(f"   API Key: {pont.agent_api_key[:20] if pont.agent_api_key else 'None'}...")
        
        # Valider les données avec le serializer
        print(f"\n🔍 Validation des données avec le serializer...")
        serializer = ScaleAgentReturnSerializer(data=agent_data)
        if serializer.is_valid():
            print(f"✅ Données valides selon le serializer")
            print(f"📋 Données validées: {serializer.validated_data}")
        else:
            print(f"❌ Erreurs de validation:")
            print(f"   {serializer.errors}")
            return
        
        # Traiter le retour d'agent
        print(f"\n🔄 Traitement du retour d'agent...")
        pont.process_agent_return(agent_data)
        
        # Vérifier les résultats
        print(f"\n📊 Après traitement:")
        print(f"   Nom: {pont.name}")
        print(f"   Code: {pont.code}")
        print(f"   IP locale: {pont.agent_local_ip}")
        print(f"   MAC: {pont.agent_mac_address}")
        print(f"   Hostname: {pont.agent_hostname}")
        print(f"   Platform: {pont.agent_platform}")
        print(f"   Version: {pont.agent_version}")
        print(f"   Statut installation: {pont.agent_installation_status}")
        print(f"   Statut réseau: {pont.agent_network_status}")
        print(f"   Statut service: {pont.agent_service_status}")
        print(f"   URL WebSocket: {pont.ws_url}")
        print(f"   Port: {pont.port}")
        print(f"   API Key: {pont.agent_api_key[:20] if pont.agent_api_key else 'None'}...")
        print(f"   Dernière communication: {pont.agent_last_communication}")
        
        # Vérifier les endpoints
        print(f"\n🔗 Endpoints:")
        print(f"   Health: {pont.agent_health_endpoint}")
        print(f"   Weigh Read: {pont.agent_weigh_read_endpoint}")
        print(f"   Weigh Stream: {pont.agent_weigh_stream_endpoint}")
        print(f"   API Endpoint: {pont.agent_api_endpoint}")
        print(f"   WebSocket Endpoint: {pont.agent_websocket_endpoint}")
        
        # Recharger depuis la base de données pour vérifier
        print(f"\n🔍 Vérification en base de données...")
        pont.refresh_from_db()
        print(f"📊 Après rechargement:")
        print(f"   Nom: {pont.name}")
        print(f"   Code: {pont.code}")
        print(f"   IP locale: {pont.agent_local_ip}")
        print(f"   MAC: {pont.agent_mac_address}")
        print(f"   Hostname: {pont.agent_hostname}")
        print(f"   Platform: {pont.agent_platform}")
        print(f"   Version: {pont.agent_version}")
        print(f"   Statut installation: {pont.agent_installation_status}")
        print(f"   Statut réseau: {pont.agent_network_status}")
        print(f"   Statut service: {pont.agent_service_status}")
        print(f"   URL WebSocket: {pont.ws_url}")
        print(f"   Port: {pont.port}")
        print(f"   API Key: {pont.agent_api_key[:20] if pont.agent_api_key else 'None'}...")
        print(f"   Dernière communication: {pont.agent_last_communication}")
        
        print(f"\n🎉 Test terminé avec succès!")
        
    except PontBascule.DoesNotExist:
        print(f"❌ Pont bascule avec l'ID {pont_id} non trouvé")
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_real_agent_return()
