#!/usr/bin/env python3
"""
Script de test simple pour l'API des produits.
"""
import os
import sys
import django
from django.test import Client
import json

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.local')
django.setup()

def test_create_product():
    """Tester la création d'un produit."""
    print("=== Test de création d'un produit ===")
    
    client = Client()
    
    # Données de test pour un produit
    product_data = {
        "nom": "Riz blanc test",
        "type": "cereales",
        "unité": "kg",
        "qualité_requise": False,
        "description": "Riz blanc de test",
        "catégorie": "Céréales",
        "prix_unitaire": 0.0,
        "poids_moyen": 1.0,
        "conditionnement": "sac",
        "statut": "actif"
    }
    
    try:
        # Test de création
        response = client.post(
            '/api/v1/weighing/api/produits/',
            data=json.dumps(product_data),
            content_type='application/json'
        )
        
        print(f"Status: {response.status_code}")
        print(f"Response: {response.content}")
        
        if response.status_code == 201:
            print("✅ Produit créé avec succès")
        elif response.status_code == 400:
            print("❌ Erreur de validation:")
            try:
                errors = json.loads(response.content)
                for field, error_list in errors.items():
                    print(f"  - {field}: {error_list}")
            except:
                print(f"  Erreur: {response.content}")
        else:
            print(f"❌ Erreur inattendue: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")

def test_list_products():
    """Tester la liste des produits."""
    print("\n=== Test de la liste des produits ===")
    
    client = Client()
    
    try:
        response = client.get('/api/v1/weighing/api/produits/')
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ Liste des produits accessible")
            try:
                data = json.loads(response.content)
                print(f"  Nombre de produits: {data.get('count', 'N/A')}")
            except:
                print("  Réponse non-JSON")
        else:
            print(f"❌ Erreur: {response.content}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == '__main__':
    print("Démarrage des tests de l'API des produits...")
    
    test_create_product()
    test_list_products()
    
    print("\n=== Tests terminés ===")
