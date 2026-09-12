#!/usr/bin/env python
"""
Script de test pour vérifier le traitement du fichier retour d'agent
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

def test_agent_return_processing():
    """Teste le traitement du fichier retour d'agent"""
    
    print("🧪 Test du traitement du fichier retour d'agent")
    print("=" * 60)
    
    # Charger le fichier de retour
    try:
        with open('../return_data.json', 'r', encoding='utf-8') as f:
            agent_data = json.load(f)
        print(f"✅ Fichier retour chargé: {len(agent_data)} champs")
    except Exception as e:
        print(f"❌ Erreur lors du chargement du fichier: {e}")
        return
    
    # Valider avec le serializer
    print("\n🔍 Validation avec le serializer...")
    serializer = ScaleAgentReturnSerializer(data=agent_data)
    if serializer.is_valid():
        print("✅ Validation réussie")
        print(f"📋 Données validées: {serializer.validated_data.keys()}")
    else:
        print("❌ Validation échouée")
        print(f"🚨 Erreurs: {serializer.errors}")
        return
    
    # Trouver un pont bascule pour tester
    try:
        pont_bascule = PontBascule.objects.first()
        if not pont_bascule:
            print("❌ Aucun pont bascule trouvé dans la base de données")
            return
        
        print(f"\n🏗️ Pont bascule trouvé: {pont_bascule.name} (ID: {pont_bascule.id})")
        print(f"📍 Code: {pont_bascule.code}")
        print(f"🌐 URL WebSocket actuelle: {pont_bascule.ws_url}")
        print(f"🔌 Port actuel: {pont_bascule.port}")
        
        # Afficher les informations actuelles de l'agent
        print(f"\n📊 Informations actuelles de l'agent:")
        print(f"   IP locale: {pont_bascule.agent_local_ip}")
        print(f"   MAC: {pont_bascule.agent_mac_address}")
        print(f"   Hostname: {pont_bascule.agent_hostname}")
        print(f"   Platform: {pont_bascule.agent_platform}")
        print(f"   Version: {pont_bascule.agent_version}")
        print(f"   Statut installation: {pont_bascule.agent_installation_status}")
        print(f"   Statut réseau: {pont_bascule.agent_network_status}")
        print(f"   Statut service: {pont_bascule.agent_service_status}")
        
        # Traiter le retour d'agent
        print(f"\n🔄 Traitement du retour d'agent...")
        updated_pont = pont_bascule.process_agent_return(agent_data)
        
        # Afficher les informations mises à jour
        print(f"\n✅ Informations mises à jour:")
        print(f"   IP locale: {updated_pont.agent_local_ip}")
        print(f"   MAC: {updated_pont.agent_mac_address}")
        print(f"   Hostname: {updated_pont.agent_hostname}")
        print(f"   Platform: {updated_pont.agent_platform}")
        print(f"   Version: {updated_pont.agent_version}")
        print(f"   Statut installation: {updated_pont.agent_installation_status}")
        print(f"   Statut réseau: {updated_pont.agent_network_status}")
        print(f"   Statut service: {updated_pont.agent_service_status}")
        print(f"   URL WebSocket: {updated_pont.ws_url}")
        print(f"   Port: {updated_pont.port}")
        print(f"   Dernière communication: {updated_pont.agent_last_communication}")
        
        # Vérifier que les données ont été sauvegardées
        pont_bascule.refresh_from_db()
        print(f"\n💾 Vérification de la sauvegarde:")
        print(f"   IP locale sauvegardée: {pont_bascule.agent_local_ip}")
        print(f"   MAC sauvegardée: {pont_bascule.agent_mac_address}")
        print(f"   Hostname sauvegardé: {pont_bascule.agent_hostname}")
        print(f"   Platform sauvegardée: {pont_bascule.agent_platform}")
        print(f"   Version sauvegardée: {pont_bascule.agent_version}")
        print(f"   Statut installation sauvegardé: {pont_bascule.agent_installation_status}")
        print(f"   Statut réseau sauvegardé: {pont_bascule.agent_network_status}")
        print(f"   Statut service sauvegardé: {pont_bascule.agent_service_status}")
        print(f"   URL WebSocket sauvegardée: {pont_bascule.ws_url}")
        print(f"   Port sauvegardé: {pont_bascule.port}")
        print(f"   Dernière communication sauvegardée: {pont_bascule.agent_last_communication}")
        
        print(f"\n🎉 Test terminé avec succès!")
        
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_agent_return_processing()
