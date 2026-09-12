#!/usr/bin/env python
"""
Script de debug pour identifier les problèmes de longueur de champs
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

def debug_field_lengths():
    """Debug les longueurs de champs"""
    
    print("🔍 Debug des longueurs de champs")
    print("=" * 50)
    
    # Récupérer le pont bascule
    pont = PontBascule.objects.first()
    if not pont:
        print("❌ Aucun pont bascule trouvé")
        return
    
    print(f"🏗️ Pont: {pont.name}")
    
    # Vérifier les champs avec limite de 20 caractères
    fields_to_check = [
        'agent_python_version',
        'agent_service_startup_type', 
        'agent_balance_baud_rate',
        'agent_version'
    ]
    
    for field_name in fields_to_check:
        value = getattr(pont, field_name)
        length = len(str(value)) if value else 0
        max_length = pont._meta.get_field(field_name).max_length
        print(f"📊 {field_name}: '{value}' (longueur: {length}, max: {max_length})")
        
        if length > max_length:
            print(f"   ❌ PROBLÈME: {length} > {max_length}")
        else:
            print(f"   ✅ OK")
    
    # Vérifier les champs avec limite de 17 caractères
    print(f"\n📊 agent_mac_address: '{pont.agent_mac_address}' (longueur: {len(str(pont.agent_mac_address)) if pont.agent_mac_address else 0}, max: 17)")
    
    # Vérifier les champs avec limite de 15 caractères
    print(f"📊 agent_detected_subnet_mask: '{pont.agent_detected_subnet_mask}' (longueur: {len(str(pont.agent_detected_subnet_mask)) if pont.agent_detected_subnet_mask else 0}, max: 15)")
    print(f"📊 agent_configured_subnet_mask: '{pont.agent_configured_subnet_mask}' (longueur: {len(str(pont.agent_configured_subnet_mask)) if pont.agent_configured_subnet_mask else 0}, max: 15)")

if __name__ == '__main__':
    debug_field_lengths()
