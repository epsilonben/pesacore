#!/usr/bin/env python3
"""
Script de test pour reproduire exactement l'erreur 400.
"""

import os
import sys
import django
import json

# Configuration Django
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from weighing.models import Camion
from weighing.serializers import CamionUpdateSerializer

User = get_user_model()

def test_400_error():
    """Test pour reproduire l'erreur 400."""
    
    print("=== Test de reproduction de l'erreur 400 ===")
    
    # 1. Créer ou récupérer un utilisateur de test
    try:
        user, created = User.objects.get_or_create(
            username='testuser6',
            defaults={
                'email': 'test6@example.com',
                'password': 'testpass123'
            }
        )
        if created:
            user.set_password('testpass123')
            user.save()
            print(f"✓ Utilisateur créé: {user.username}")
        else:
            print(f"✓ Utilisateur existant récupéré: {user.username}")
    except Exception as e:
        print(f"✗ Erreur utilisateur: {e}")
        return
    
    # 2. Créer un camion de test
    try:
        # Supprimer les anciens camions de test
        Camion.objects.filter(immatriculation__startswith='TEST').delete()
        
        # Créer un camion de test
        camion = Camion.objects.create(
            immatriculation='TEST777DEF',
            marque='Test Brand',
            modele='Test Model',
            capacite=5000,
            proprietaire='Test Owner'
        )
        
        print(f"✓ Camion de test créé: {camion.immatriculation} (ID: {camion.id})")
    except Exception as e:
        print(f"✗ Erreur création camion: {e}")
        return
    
    # 3. Tester différentes données qui pourraient causer l'erreur 400
    test_cases = [
        {
            'name': 'Données avec null',
            'data': {
                'marque': 'Updated Brand',
                'modele': 'Updated Model',
                'capacite': 6000,
                'proprietaire': 'Updated Owner',
                'tare_theorique': None
            }
        },
        {
            'name': 'Données avec chaîne vide',
            'data': {
                'marque': 'Updated Brand',
                'modele': 'Updated Model',
                'capacite': 6000,
                'proprietaire': 'Updated Owner',
                'tare_theorique': ''
            }
        },
        {
            'name': 'Données avec nombre négatif',
            'data': {
                'marque': 'Updated Brand',
                'modele': 'Updated Model',
                'capacite': -1000,
                'proprietaire': 'Updated Owner',
                'tare_theorique': 2500
            }
        },
        {
            'name': 'Données avec marque vide',
            'data': {
                'marque': '',
                'modele': 'Updated Model',
                'capacite': 6000,
                'proprietaire': 'Updated Owner',
                'tare_theorique': 2500
            }
        },
        {
            'name': 'Données avec type incorrect',
            'data': {
                'marque': 'Updated Brand',
                'modele': 'Updated Model',
                'capacite': 'invalid',
                'proprietaire': 'Updated Owner',
                'tare_theorique': 'invalid'
            }
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n--- Test {i}: {test_case['name']} ---")
        
        # Test du serializer directement
        serializer = CamionUpdateSerializer(camion, data=test_case['data'], partial=True)
        
        if serializer.is_valid():
            print("✓ Serializer valide")
            try:
                updated_camion = serializer.save()
                print(f"✓ Camion mis à jour: {updated_camion.marque}")
            except Exception as e:
                print(f"✗ Erreur lors de la sauvegarde: {e}")
        else:
            print("✗ Serializer invalide")
            print(f"Erreurs: {json.dumps(serializer.errors, indent=2)}")
    
    # 4. Nettoyer
    try:
        Camion.objects.filter(immatriculation__startswith='TEST').delete()
        user.delete()
        print("\n✓ Données de test nettoyées")
    except Exception as e:
        print(f"✗ Erreur nettoyage: {e}")

if __name__ == "__main__":
    test_400_error()
