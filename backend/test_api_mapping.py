#!/usr/bin/env python
"""
Script de test pour vérifier le mapping API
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
from pont_bascule.serializers import PontBasculeSerializer

def test_api_mapping():
    """Teste le mapping de l'API"""
    
    print("🧪 Test du mapping de l'API")
    print("=" * 60)
    
    # Récupérer le pont bascule
    pont = PontBascule.objects.first()
    if not pont:
        print("❌ Aucun pont bascule trouvé")
        return
    
    print(f"🏗️ Pont: {pont.name}")
    
    # Sérialiser avec l'API
    serializer = PontBasculeSerializer(pont)
    api_data = serializer.data
    
    print(f"\n📊 Données de l'API:")
    print(f"   ID: {api_data.get('id')}")
    print(f"   Code: {api_data.get('code')}")
    print(f"   Nom: {api_data.get('name')}")
    print(f"   URL WebSocket: {api_data.get('ws_url')}")
    print(f"   Port: {api_data.get('port')}")
    print(f"   IP Réseau: {api_data.get('network_ip_address')}")
    print(f"   IP Agent: {api_data.get('agent_local_ip')}")
    print(f"   Hostname: {api_data.get('agent_hostname')}")
    print(f"   Plateforme: {api_data.get('agent_platform')}")
    print(f"   Clé API: {api_data.get('api_key')}")
    print(f"   Endpoint santé: {api_data.get('agent_health_endpoint')}")
    print(f"   Endpoint lecture: {api_data.get('agent_weigh_read_endpoint')}")
    print(f"   Endpoint stream: {api_data.get('agent_weigh_stream_endpoint')}")
    
    # Vérifier les champs critiques
    print(f"\n🔍 Vérifications critiques:")
    print(f"   URL WebSocket présente: {'✅' if api_data.get('ws_url') else '❌'}")
    print(f"   Port présent: {'✅' if api_data.get('port') else '❌'}")
    print(f"   IP Agent présente: {'✅' if api_data.get('agent_local_ip') else '❌'}")
    print(f"   Hostname présent: {'✅' if api_data.get('agent_hostname') else '❌'}")
    print(f"   Plateforme présente: {'✅' if api_data.get('agent_platform') else '❌'}")
    print(f"   Clé API présente: {'✅' if api_data.get('api_key') else '❌'}")
    print(f"   Endpoints présents: {'✅' if api_data.get('agent_health_endpoint') else '❌'}")
    
    # Afficher la structure complète
    print(f"\n📋 Structure complète de l'API:")
    print(json.dumps(api_data, indent=2, default=str))

if __name__ == "__main__":
    test_api_mapping()
