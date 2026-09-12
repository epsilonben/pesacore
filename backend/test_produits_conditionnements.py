#!/usr/bin/env python3
"""
Script de test pour les endpoints API des produits et conditionnements.
"""
import os
import sys
import django
from django.test import Client
from django.urls import reverse

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.local')
django.setup()

def test_produits_api():
    """Tester l'API des produits."""
    print("=== Test de l'API des produits ===")
    
    client = Client()
    
    # Test de la liste des produits
    try:
        response = client.get('/api/v1/weighing/api/produits/')
        print(f"Liste des produits - Status: {response.status_code}")
        if response.status_code == 200:
            print("✓ Endpoint des produits accessible")
        else:
            print(f"✗ Erreur: {response.content}")
    except Exception as e:
        print(f"✗ Exception: {e}")
    
    # Test des types de produits disponibles
    try:
        response = client.get('/api/v1/weighing/api/produits/types_disponibles/')
        print(f"Types disponibles - Status: {response.status_code}")
        if response.status_code == 200:
            print("✓ Endpoint des types de produits accessible")
        else:
            print(f"✗ Erreur: {response.content}")
    except Exception as e:
        print(f"✗ Exception: {e}")

def test_conditionnements_api():
    """Tester l'API des conditionnements."""
    print("\n=== Test de l'API des conditionnements ===")
    
    client = Client()
    
    # Test de la liste des conditionnements
    try:
        response = client.get('/api/v1/weighing/api/conditionnements/')
        print(f"Liste des conditionnements - Status: {response.status_code}")
        if response.status_code == 200:
            print("✓ Endpoint des conditionnements accessible")
        else:
            print(f"✗ Erreur: {response.content}")
    except Exception as e:
        print(f"✗ Exception: {e}")

def test_admin_access():
    """Tester l'accès à l'admin Django."""
    print("\n=== Test de l'admin Django ===")
    
    client = Client()
    
    # Test de la page d'admin
    try:
        response = client.get('/admin/')
        print(f"Admin Django - Status: {response.status_code}")
        if response.status_code in [200, 302]:  # 302 = redirection vers login
            print("✓ Admin Django accessible")
        else:
            print(f"✗ Erreur: {response.content}")
    except Exception as e:
        print(f"✗ Exception: {e}")

if __name__ == '__main__':
    print("Démarrage des tests de l'API des produits et conditionnements...")
    
    test_produits_api()
    test_conditionnements_api()
    test_admin_access()
    
    print("\n=== Tests terminés ===")
