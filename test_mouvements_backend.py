#!/usr/bin/env python3
"""
Script de test pour vérifier les mouvements de stock côté backend.
"""

import os
import sys
import django

# Configuration Django
sys.path.append('backend/src')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pont_bascule.settings')
django.setup()

from weighing.models import MouvementStock
from weighing.serializers import MouvementStockSerializer
import json

def test_mouvements():
    """Test des mouvements de stock avec les relations."""
    print("=== Test des mouvements de stock ===")
    
    # Récupérer quelques mouvements avec select_related
    mouvements = MouvementStock.objects.select_related(
        'produit',
        'pesee', 
        'magasin_source',
        'magasin_destination',
        'operateur'
    ).all()[:5]
    
    print(f"Nombre de mouvements trouvés: {mouvements.count()}")
    
    for mouvement in mouvements:
        print(f"\n--- Mouvement {mouvement.id} ---")
        print(f"Référence: {mouvement.reference}")
        print(f"Produit: {mouvement.produit}")
        print(f"Produit nom: {mouvement.produit.nom if mouvement.produit else 'None'}")
        print(f"Pesée: {mouvement.pesee}")
        print(f"Pesée référence: {mouvement.pesee.reference if mouvement.pesee else 'None'}")
        print(f"Magasin source: {mouvement.magasin_source}")
        print(f"Magasin source nom: {mouvement.magasin_source.nom if mouvement.magasin_source else 'None'}")
        print(f"Magasin destination: {mouvement.magasin_destination}")
        print(f"Magasin destination nom: {mouvement.magasin_destination.nom if mouvement.magasin_destination else 'None'}")
        print(f"Opérateur: {mouvement.operateur}")
        if mouvement.operateur:
            print(f"Opérateur nom complet: {mouvement.operateur.get_full_name()}")
            print(f"Opérateur username: {mouvement.operateur.username}")
        print(f"Date mouvement: {mouvement.date_mouvement}")
        print(f"Sens: {mouvement.sens}")
        print(f"Quantité: {mouvement.quantite}")
        
        # Test du serializer
        serializer = MouvementStockSerializer(mouvement)
        data = serializer.data
        print(f"\n--- Données sérialisées ---")
        print(f"produit_nom: {data.get('produit_nom')}")
        print(f"pesee_reference: {data.get('pesee_reference')}")
        print(f"magasin_source_nom: {data.get('magasin_source_nom')}")
        print(f"magasin_destination_nom: {data.get('magasin_destination_nom')}")
        print(f"operateur_nom: {data.get('operateur_nom')}")
        print(f"date_mouvement_display: {data.get('date_mouvement_display')}")
        print(f"sens_display: {data.get('sens_display')}")
        print(f"type_sortie_display: {data.get('type_sortie_display')}")

if __name__ == "__main__":
    test_mouvements()
