#!/usr/bin/env python
"""
Script pour charger toutes les données de test dans l'ordre correct.
"""
import os
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.dev')
django.setup()

from django.core.management import call_command

def load_all_fixtures():
    """Charge toutes les fixtures dans l'ordre correct."""
    
    fixtures = [
        'src/weighing/fixtures/fournisseurs.json',
        'src/weighing/fixtures/clients.json',
        'src/weighing/fixtures/exportateurs.json',
        'src/weighing/fixtures/conditionnements.json',
        'src/weighing/fixtures/produits.json',
        'src/weighing/fixtures/ponts_bascule.json',
        'src/weighing/fixtures/camions.json',
        'src/weighing/fixtures/remorques.json',
        'src/weighing/fixtures/chauffeurs.json',
    ]
    
    for fixture in fixtures:
        try:
            print(f"Chargement de {fixture}...")
            call_command('loaddata', fixture)
            print(f"✅ {fixture} chargé avec succès")
        except Exception as e:
            print(f"❌ Erreur lors du chargement de {fixture}: {e}")
            continue
    
    print("\n🎉 Chargement terminé !")

if __name__ == '__main__':
    load_all_fixtures()
