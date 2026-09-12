#!/usr/bin/env python
"""
Script de test pour la sauvegarde seule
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

def test_save_only():
    """Test de la sauvegarde seule sans modification"""
    
    print("🧪 Test de la sauvegarde seule")
    print("=" * 50)
    
    # Récupérer le pont bascule
    pont = PontBascule.objects.first()
    if not pont:
        print("❌ Aucun pont bascule trouvé")
        return
    
    print(f"🏗️ Pont: {pont.name}")
    print(f"📊 Avant sauvegarde:")
    print(f"   IP locale: {pont.agent_local_ip}")
    print(f"   Hostname: {pont.agent_hostname}")
    print(f"   Platform: {pont.agent_platform}")
    
    # Essayer de sauvegarder sans modification
    print(f"\n💾 Tentative de sauvegarde sans modification...")
    try:
        pont.save()
        print(f"✅ Sauvegarde réussie!")
    except Exception as e:
        print(f"❌ Erreur lors de la sauvegarde: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_save_only()
