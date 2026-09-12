#!/usr/bin/env python
"""
Script de test complet pour le traitement du fichier retour d'agent
"""
import os
import sys
import django
from pathlib import Path

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.dev')
sys.path.insert(0, str(Path(__file__).parent / 'src'))

# Initialiser Django
django.setup()

from pont_bascule.models import PontBascule

def test_complete_agent_return():
    """Teste le traitement complet du fichier retour d'agent"""
    
    print("🧪 Test complet du traitement du fichier retour d'agent")
    print("=" * 70)
    
    # Récupérer le pont bascule
    pont = PontBascule.objects.first()
    if not pont:
        print("❌ Aucun pont bascule trouvé")
        return
    
    print(f"🏗️ Pont: {pont.name}")
    print(f"📊 AVANT traitement:")
    print(f"   IP réseau: {pont.network_ip_address}")
    print(f"   Hostname: {pont.agent_hostname}")
    print(f"   Plateforme: {pont.agent_platform}")
    print(f"   Clé API: {pont.api_key}")
    print(f"   Endpoint santé: {pont.agent_health_endpoint}")
    print(f"   Endpoint lecture: {pont.agent_weigh_read_endpoint}")
    print(f"   Endpoint stream: {pont.agent_weigh_stream_endpoint}")
    
    # Données complètes du fichier retour
    agent_data = {
        "version": "1.0.0",
        "metadata": {
            "generated_at": "2025-08-28T14:55:03.669571Z",
            "pont_bascule_id": str(pont.id),
            "site_id": 2,
            "tenant_id": 1,
            "installation_completed": True
        },
        "configuration": {
            "pontBasculeId": str(pont.id),
            "pontBasculeName": "Pont principal Pesacore",
            "pontBasculeCode": "941164",
            "tenantId": 1,
            "tenantName": "Pesacore",
            "tenantCode": "PESACORE",
            "siteId": 2,
            "siteName": "Site Pesacore Abidjan",
            "siteCode": "PESACORE_ABJ",
            "wsUrl": "ws://192.168.3.8:9090/weigh/stream",
            "port": 9090,
            "network": {
                "ipAddress": "192.168.3.8",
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
            "health": "http://192.168.3.8:9090/health",
            "weighRead": "http://192.168.3.8:9090/weigh/read",
            "weighStream": "ws://192.168.3.8:9090/weigh/stream"
        },
        "serviceInfo": {
            "serviceName": "ScaleAgentPesacore",
            "status": "ready_for_installation",
            "port": 9090
        }
    }
    
    print(f"\n📋 Données du fichier retour:")
    print(f"   IP réseau: {agent_data['configuration']['network']['ipAddress']}")
    print(f"   Hostname: {agent_data['configuration']['network']['hostname']}")
    print(f"   Plateforme: {agent_data['configuration']['system']['platform']}")
    print(f"   Clé API: {agent_data['configuration']['security']['apiKey']}")
    print(f"   Endpoint santé: {agent_data['agentEndpoints']['health']}")
    print(f"   Endpoint lecture: {agent_data['agentEndpoints']['weighRead']}")
    print(f"   Endpoint stream: {agent_data['agentEndpoints']['weighStream']}")
    
    # Traiter le fichier retour
    print(f"\n🔄 Traitement du fichier retour...")
    success = pont.process_agent_return(agent_data)
    
    if success:
        print(f"\n✅ APRÈS traitement:")
        print(f"   IP réseau: {pont.network_ip_address}")
        print(f"   Hostname: {pont.agent_hostname}")
        print(f"   Plateforme: {pont.agent_platform}")
        print(f"   Clé API: {pont.api_key}")
        print(f"   Endpoint santé: {pont.agent_health_endpoint}")
        print(f"   Endpoint lecture: {pont.agent_weigh_read_endpoint}")
        print(f"   Endpoint stream: {pont.agent_weigh_stream_endpoint}")
        
        # Vérifier que les valeurs ont été mises à jour
        print(f"\n🔍 Vérifications:")
        print(f"   IP réseau mise à jour: {'✅' if pont.network_ip_address == '192.168.3.8' else '❌'}")
        print(f"   Hostname mis à jour: {'✅' if pont.agent_hostname == 'LLV_DG_AICG02' else '❌'}")
        print(f"   Plateforme mise à jour: {'✅' if pont.agent_platform == 'Windows' else '❌'}")
        print(f"   Clé API mise à jour: {'✅' if pont.api_key == 'NLXCp0aQjOeymWDMD7noA2SaMOhtYKpd' else '❌'}")
        print(f"   Endpoint santé mis à jour: {'✅' if pont.agent_health_endpoint == 'http://192.168.3.8:9090/health' else '❌'}")
        print(f"   Endpoint lecture mis à jour: {'✅' if pont.agent_weigh_read_endpoint == 'http://192.168.3.8:9090/weigh/read' else '❌'}")
        print(f"   Endpoint stream mis à jour: {'✅' if pont.agent_weigh_stream_endpoint == 'ws://192.168.3.8:9090/weigh/stream' else '❌'}")
    else:
        print("❌ Échec du traitement du fichier retour")

if __name__ == "__main__":
    test_complete_agent_return()
