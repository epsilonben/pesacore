#!/usr/bin/env python
"""
Script de test minimal pour le traitement du fichier retour d'agent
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

def test_minimal_agent_return():
    """Test minimal du traitement du fichier retour d'agent"""
    
    print("🧪 Test minimal du traitement du fichier retour d'agent")
    print("=" * 60)
    
    # Données minimales du fichier retour
    agent_data = {
        "version": "1.0.0",
        "metadata": {
            "installation_completed": True
        },
        "configuration": {
            "network": {
                "ipAddress": "127.0.0.1",
                "hostname": "LLV_DG_AICG02"
            },
            "system": {
                "status": "installed",
                "platform": "Windows"
            }
        },
        "serviceInfo": {
            "serviceName": "ScaleAgentPesacore",
            "status": "ready_for_installation"
        }
    }
    
    print(f"✅ Données minimales créées")
    
    # Récupérer le pont bascule
    try:
        pont = PontBascule.objects.first()
        if not pont:
            print("❌ Aucun pont bascule trouvé")
            return
        
        print(f"🏗️ Pont sélectionné: {pont.name}")
        print(f"📊 Avant traitement:")
        print(f"   IP locale: {pont.agent_local_ip}")
        print(f"   Hostname: {pont.agent_hostname}")
        print(f"   Platform: {pont.agent_platform}")
        print(f"   Version: {pont.agent_version}")
        print(f"   Statut service: {pont.agent_service_status}")
        
        # Traitement minimal
        print(f"\n🔄 Traitement minimal...")
        
        # Mettre à jour seulement les champs essentiels
        pont.agent_version = agent_data.get('version', '')
        pont.agent_local_ip = agent_data['configuration']['network']['ipAddress']
        pont.agent_hostname = agent_data['configuration']['network']['hostname']
        pont.agent_platform = agent_data['configuration']['system']['platform']
        pont.agent_service_name = agent_data['serviceInfo']['serviceName']
        pont.agent_service_status = agent_data['serviceInfo']['status']
        
        print(f"✅ Champs mis à jour")
        
        # Sauvegarder
        print(f"💾 Sauvegarde...")
        pont.save()
        print(f"✅ Sauvegarde réussie!")
        
        # Vérifier
        print(f"\n📊 Après traitement:")
        print(f"   IP locale: {pont.agent_local_ip}")
        print(f"   Hostname: {pont.agent_hostname}")
        print(f"   Platform: {pont.agent_platform}")
        print(f"   Version: {pont.agent_version}")
        print(f"   Statut service: {pont.agent_service_status}")
        
        print(f"\n🎉 Test minimal terminé avec succès!")
        
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_minimal_agent_return()
