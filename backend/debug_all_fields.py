#!/usr/bin/env python
"""
Script de debug pour afficher tous les champs du pont bascule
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

def debug_all_fields():
    """Debug tous les champs du pont bascule"""
    
    print("🔍 Debug de tous les champs du pont bascule")
    print("=" * 60)
    
    # Récupérer le pont bascule
    pont = PontBascule.objects.first()
    if not pont:
        print("❌ Aucun pont bascule trouvé")
        return
    
    print(f"🏗️ Pont: {pont.name}")
    print(f"🆔 ID: {pont.id}")
    
    # Obtenir tous les champs du modèle
    fields = pont._meta.get_fields()
    
    print(f"\n📊 Champs avec leurs valeurs et limites:")
    print("-" * 60)
    
    for field in fields:
        if hasattr(field, 'max_length') and field.max_length:
            field_name = field.name
            try:
                value = getattr(pont, field_name)
                value_str = str(value) if value is not None else 'None'
                length = len(value_str) if value_str != 'None' else 0
                max_len = field.max_length
                
                status = "✅" if length <= max_len else "❌"
                print(f"{status} {field_name:30} = '{value_str}' (longueur: {length:2}, max: {max_len})")
                
                if length > max_len:
                    print(f"    ⚠️  PROBLÈME: {length} > {max_len}")
                    
            except Exception as e:
                print(f"❌ {field_name:30} = Erreur: {e}")
        else:
            field_name = field.name
            try:
                value = getattr(pont, field_name)
                value_str = str(value) if value is not None else 'None'
                print(f"📊 {field_name:30} = '{value_str}'")
            except Exception as e:
                print(f"❌ {field_name:30} = Erreur: {e}")

if __name__ == '__main__':
    debug_all_fields()
