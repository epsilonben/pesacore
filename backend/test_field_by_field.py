#!/usr/bin/env python
"""
Script de test pour la mise à jour champ par champ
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

def test_field_by_field():
    """Test de la mise à jour champ par champ"""
    
    print("🧪 Test de la mise à jour champ par champ")
    print("=" * 60)
    
    # Récupérer le pont bascule
    pont = PontBascule.objects.first()
    if not pont:
        print("❌ Aucun pont bascule trouvé")
        return
    
    print(f"🏗️ Pont: {pont.name}")
    
    # Test des champs un par un
    test_fields = [
        ('agent_version', '1.0.0'),
        ('agent_local_ip', '127.0.0.1'),
        ('agent_hostname', 'LLV_DG_AICG02'),
        ('agent_platform', 'Windows'),
        ('agent_service_name', 'ScaleAgentPesacore'),
        ('agent_service_status', 'ready_for_installation'),
    ]
    
    for field_name, test_value in test_fields:
        print(f"\n🔍 Test du champ: {field_name}")
        print(f"   Valeur actuelle: {getattr(pont, field_name)}")
        print(f"   Valeur de test: {test_value}")
        
        try:
            # Sauvegarder la valeur actuelle
            old_value = getattr(pont, field_name)
            
            # Mettre à jour le champ
            setattr(pont, field_name, test_value)
            
            # Essayer de sauvegarder
            print(f"   💾 Tentative de sauvegarde...")
            pont.save()
            print(f"   ✅ Sauvegarde réussie!")
            
            # Restaurer l'ancienne valeur
            setattr(pont, field_name, old_value)
            pont.save()
            print(f"   🔄 Valeur restaurée")
            
        except Exception as e:
            print(f"   ❌ ERREUR: {e}")
            # Restaurer l'ancienne valeur en cas d'erreur
            try:
                setattr(pont, field_name, old_value)
                pont.save()
                print(f"   🔄 Valeur restaurée après erreur")
            except:
                print(f"   ⚠️ Impossible de restaurer la valeur")
            break

if __name__ == '__main__':
    test_field_by_field()
