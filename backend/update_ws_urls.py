#!/usr/bin/env python3
"""
Script pour mettre à jour les URLs WebSocket des ponts bascule
de /weight vers /weigh/stream
"""

import os
import sys
import django

# Ajouter le répertoire backend au path Python
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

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
    
    # Demander confirmation
    response = input("\n❓ Continuer la mise à jour ? (y/N): ").strip().lower()
    if response not in ['y', 'yes', 'oui']:
        print("❌ Mise à jour annulée")
        return
    
    # Effectuer la mise à jour
    updated_count = 0
    for pont in ponts_to_update:
        old_url = pont.ws_url
        pont.ws_url = 'ws://127.0.0.1:9091/weigh/stream'
        pont.save()
        
        print(f"✅ {pont.name}: {old_url} → {pont.ws_url}")
        updated_count += 1
    
    print(f"\n🎉 Mise à jour terminée ! {updated_count} pont(s) bascule mis(es) à jour")
    
    # Vérifier le résultat
    print("\n🔍 Vérification après mise à jour...")
    remaining_old_urls = PontBascule.objects.filter(ws_url='ws://127.0.0.1:9090/weight')
    if remaining_old_urls.exists():
        print(f"⚠️  {remaining_old_urls.count()} pont(s) bascule ont encore l'ancienne URL:")
        for pont in remaining_old_urls:
            print(f"  - {pont.name}: {pont.ws_url}")
    else:
        print("✅ Tous les ponts bascule ont été mis à jour avec succès !")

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

def main():
    """
    Fonction principale
    """
    print("🚀 Script de mise à jour des URLs WebSocket des ponts bascule")
    print("=" * 60)
    
    while True:
        print("\nOptions disponibles:")
        print("1. Afficher les URLs actuelles")
        print("2. Mettre à jour les URLs")
        print("3. Quitter")
        
        choice = input("\nChoisissez une option (1-3): ").strip()
        
        if choice == '1':
            show_current_urls()
        elif choice == '2':
            update_ws_urls()
        elif choice == '3':
            print("👋 Au revoir !")
            break
        else:
            print("❌ Option invalide, veuillez choisir 1, 2 ou 3")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Script interrompu par l'utilisateur")
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
