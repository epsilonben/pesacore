#!/usr/bin/env python3
"""
Script simple pour mettre à jour les URLs WebSocket directement dans Django
"""

import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pont_bascule.settings')
django.setup()

from pont_bascule.models import PontBascule

def update_ws_urls():
    """
    Met à jour toutes les URLs WebSocket de /weight vers /weigh/stream
    """
    print("🔍 Recherche des ponts bascule avec l'ancienne URL WebSocket...")
    
    # Trouver tous les ponts bascule avec l'ancienne URL
    ponts_to_update = PontBascule.objects.filter(ws_url='ws://127.0.0.1:9090/weight')
    
    if not ponts_to_update.exists():
        print("✅ Aucun pont bascule à mettre à jour trouvé")
        return
    
    print(f"📊 {ponts_to_update.count()} pont(s) bascule trouvé(s) avec l'ancienne URL")
    
    # Afficher les détails avant mise à jour
    for pont in ponts_to_update:
        print(f"  - {pont.name} (ID: {pont.id})")
        print(f"    Ancienne URL: {pont.ws_url}")
    
    # Effectuer la mise à jour
    updated_count = 0
    for pont in ponts_to_update:
        old_url = pont.ws_url
        pont.ws_url = 'ws://127.0.0.1:9091/weigh/stream'
        pont.save()
        
        print(f"✅ {pont.name}: {old_url} → {pont.ws_url}")
        updated_count += 1
    
    print(f"\n🎉 Mise à jour terminée ! {updated_count} pont(s) bascule mis(es) à jour")

def show_current_urls():
    """
    Affiche toutes les URLs WebSocket actuelles
    """
    print("🔍 URLs WebSocket actuelles des ponts bascule:")
    print("-" * 60)
    
    ponts = PontBascule.objects.all().order_by('name')
    
    if not ponts.exists():
        print("❌ Aucun pont bascule trouvé")
        return
    
    for pont in ponts:
        status = "🟢 OK" if pont.ws_url == 'ws://127.0.0.1:9091/weigh/stream' else "🔴 À mettre à jour"
        print(f"{status} {pont.name}: {pont.ws_url}")

if __name__ == '__main__':
    try:
        print("🚀 Mise à jour des URLs WebSocket des ponts bascule")
        print("=" * 60)
        
        # Afficher l'état actuel
        show_current_urls()
        
        print("\n" + "=" * 60)
        
        # Mettre à jour
        update_ws_urls()
        
        print("\n" + "=" * 60)
        
        # Vérifier le résultat
        print("🔍 Vérification après mise à jour...")
        show_current_urls()
        
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
