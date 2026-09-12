#!/usr/bin/env python
"""
Script de test Django pour le traitement du fichier retour d'agent
"""
import os
import sys
import django
import json
from pathlib import Path
from django.utils import timezone

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.dev')
sys.path.insert(0, str(Path(__file__).parent / 'src'))

# Initialiser Django
django.setup()

from pont_bascule.models import PontBascule
from pont_bascule.serializers import ScaleAgentReturnSerializer

def test_agent_return_processing():
    """Teste le traitement du fichier retour d'agent"""
    
    print("🧪 Test du traitement du fichier retour d'agent")
    print("=" * 60)
    
    # Données simulées basées sur le fichier return_data.json
    agent_data = {
        "version": "1.0.0",
        "metadata": {
            "installation_completed": True,
            "service_status": "running",
            "endpoints_count": 5
        },
        "system_info": {
            "local_ip": "192.168.1.100",
            "mac_address": "00:11:22:33:44:55",
            "hostname": "pont-bascule-001",
            "platform": "Linux",
            "python_version": "3.9.0"
        },
        "network_config": {
            "detected_local_ip": "192.168.1.100",
            "detected_gateway": "192.168.1.1",
            "detected_dns": "8.8.8.8",
            "detected_subnet_mask": "255.255.255.0",
            "configured_local_ip": "192.168.1.100",
            "configured_gateway": "192.168.1.1",
            "configured_dns": "8.8.8.8",
            "configured_subnet_mask": "255.255.255.0"
        },
        "service_info": {
            "service_name": "pont-bascule-agent",
            "service_display_name": "Pont Bascule Agent Service",
            "service_startup_type": "automatic",
            "service_status": "running"
        },
        "balance_info": {
            "connected": True,
            "model": "Sartorius BL150",
            "serial_number": "SN123456789",
            "calibration_date": "2024-01-15",
            "next_calibration": "2025-01-15",
            "port": "COM3",
            "baud_rate": "9600"
        },
        "api_info": {
            "api_key": "test-api-key-12345",
            "key_generated_at": timezone.now().isoformat(),
            "key_length": 32,
            "log_level": "INFO",
            "heartbeat_interval": 30,
            "max_retries": 3,
            "sync_interval": 2
        },
        "endpoints": {
            "api_endpoint": "http://192.168.1.100:8080/api",
            "websocket_endpoint": "ws://192.168.1.100:8080/ws",
            "health_endpoint": "http://192.168.1.100:8080/health",
            "weigh_read_endpoint": "http://192.168.1.100:8080/weigh/read",
            "weigh_stream_endpoint": "ws://192.168.1.100:8080/weigh/stream"
        }
    }
    
    print(f"✅ Données simulées créées: {len(agent_data)} sections")
    print(f"📊 Structure: {list(agent_data.keys())}")
    
    # Récupérer le premier pont bascule
    try:
        pont = PontBascule.objects.first()
        if not pont:
            print("❌ Aucun pont bascule trouvé dans la base de données")
            return
        
        print(f"🏗️ Pont sélectionné: {pont.name} (ID: {pont.id})")
        print(f"📊 Avant traitement:")
        print(f"   IP locale: {pont.agent_local_ip}")
        print(f"   MAC: {pont.agent_mac_address}")
        print(f"   Hostname: {pont.agent_hostname}")
        print(f"   Platform: {pont.agent_platform}")
        print(f"   Version: {pont.agent_version}")
        print(f"   Statut installation: {pont.agent_installation_status}")
        print(f"   Statut réseau: {pont.agent_network_status}")
        print(f"   Statut service: {pont.agent_service_status}")
        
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
        
        # Sauvegarder les modifications
        print(f"💾 Sauvegarde des modifications...")
        pont.save()
        
        # Vérifier les résultats
        print(f"\n📊 Après traitement:")
        print(f"   IP locale: {pont.agent_local_ip}")
        print(f"   MAC: {pont.agent_mac_address}")
        print(f"   Hostname: {pont.agent_hostname}")
        print(f"   Platform: {pont.agent_platform}")
        print(f"   Version: {pont.agent_version}")
        print(f"   Statut installation: {pont.agent_installation_status}")
        print(f"   Statut réseau: {pont.agent_network_status}")
        print(f"   Statut service: {pont.agent_service_status}")
        print(f"   Dernière communication: {pont.agent_last_communication}")
        
        # Recharger depuis la base de données pour vérifier
        print(f"\n🔍 Vérification en base de données...")
        pont.refresh_from_db()
        print(f"📊 Après rechargement:")
        print(f"   IP locale: {pont.agent_local_ip}")
        print(f"   MAC: {pont.agent_mac_address}")
        print(f"   Hostname: {pont.agent_hostname}")
        print(f"   Platform: {pont.agent_platform}")
        print(f"   Version: {pont.agent_version}")
        print(f"   Statut installation: {pont.agent_installation_status}")
        print(f"   Statut réseau: {pont.agent_network_status}")
        print(f"   Statut service: {pont.agent_service_status}")
        print(f"   Dernière communication: {pont.agent_last_communication}")
        
        print(f"\n🎉 Test terminé!")
        
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_agent_return_processing()
