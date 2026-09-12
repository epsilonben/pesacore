#!/usr/bin/env python
"""
Script pour afficher tous les détails d'un pont bascule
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

def show_pont_bascule_details():
    """Affiche tous les détails d'un pont bascule"""
    
    print("🔍 Détails des Ponts Bascule")
    print("=" * 60)
    
    # Récupérer tous les ponts bascule
    ponts = PontBascule.objects.all()
    
    if not ponts:
        print("❌ Aucun pont bascule trouvé")
        return
    
    for pont in ponts:
        print(f"\n🏗️ PONT BASCULE: {pont.name}")
        print(f"🆔 ID: {pont.id}")
        print(f"📋 Code: {pont.code}")
        print(f"📍 Localisation: {pont.location}")
        print(f"📝 Description: {pont.description}")
        print(f"⭐ Par défaut: {pont.is_default}")
        print(f"📊 Statut: {pont.status}")
        
        print(f"\n🌐 CONFIGURATION RÉSEAU:")
        print(f"   URL WebSocket: {pont.ws_url}")
        print(f"   Port: {pont.port}")
        print(f"   IP Réseau: {pont.network_ip_address}")
        print(f"   Sous-réseau: {pont.network_subnet}")
        print(f"   Passerelle: {pont.network_gateway}")
        print(f"   DNS: {pont.network_dns}")
        
        print(f"\n⚖️ CONFIGURATION BALANCE:")
        print(f"   Unité: {pont.scale_unit}")
        print(f"   Précision: {pont.scale_precision}")
        print(f"   Seuil de stabilité: {pont.stability_threshold}")
        
        print(f"\n🔧 CONFIGURATION AGENT:")
        print(f"   Version: {pont.agent_version}")
        print(f"   IP Locale: {pont.agent_local_ip}")
        print(f"   Adresse MAC: {pont.agent_mac_address}")
        print(f"   Nom d'hôte: {pont.agent_hostname}")
        print(f"   Plateforme: {pont.agent_platform}")
        print(f"   Version Python: {pont.agent_python_version}")
        print(f"   Statut Installation: {pont.agent_installation_status}")
        print(f"   Statut Réseau: {pont.agent_network_status}")
        print(f"   Statut Service: {pont.agent_service_status}")
        print(f"   Nom Service: {pont.agent_service_name}")
        
        print(f"\n🔑 SÉCURITÉ:")
        print(f"   Clé API: {pont.api_key}")
        print(f"   Clé Secrète: {pont.api_secret_key}")
        print(f"   Authentification requise: {pont.require_authentication}")
        print(f"   Origines autorisées: {pont.allowed_origins}")
        
        print(f"\n📅 INFORMATIONS TEMPORELLES:")
        print(f"   Créé le: {pont.created_at}")
        print(f"   Modifié le: {pont.updated_at}")
        print(f"   Dernière communication: {pont.agent_last_communication}")
        
        print(f"\n🏢 ORGANISATION:")
        print(f"   Tenant ID: {pont.tenant_id}")
        print(f"   Site ID: {pont.site_id}")
        
        print("-" * 60)

if __name__ == "__main__":
    show_pont_bascule_details()
