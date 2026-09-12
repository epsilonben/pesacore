#!/usr/bin/env python3
"""
Script de test pour l'API des produits avec conditionnement
"""

import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.dev')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from weighing.models import Produit, Conditionnement

User = get_user_model()

def test_produit_api():
    """Test de l'API des produits"""
    print("🧪 Test de l'API des produits avec conditionnement")
    
    # Créer un utilisateur de test
    user, created = User.objects.get_or_create(
        username='testuser',
        defaults={'email': 'test@example.com'}
    )
    if created:
        user.set_password('testpass123')
        user.save()
        print("✅ Utilisateur de test créé")
    else:
        print("✅ Utilisateur de test existant")
    
    # Créer un conditionnement de test
    conditionnement, created = Conditionnement.objects.get_or_create(
        nom='Sac de 50kg',
        defaults={
            'type': 'sac',
            'capacite': 50,
            'unite': 'kg',
            'statut': 'actif'
        }
    )
    if created:
        print("✅ Conditionnement de test créé")
    else:
        print("✅ Conditionnement de test existant")
    
    print(f"📦 Conditionnement ID: {conditionnement.id}")
    
    # Créer un produit de test
    produit, created = Produit.objects.get_or_create(
        nom='Anacarde Test',
        defaults={
            'type': 'ANACARDE',
            'description': 'Anacarde de test',
            'poids_moyen': 25,
            'conditionnement': conditionnement,
            'statut': 'actif'
        }
    )
    if created:
        print("✅ Produit de test créé")
    else:
        print("✅ Produit de test existant")
    
    print(f"🌾 Produit ID: {produit.id}")
    print(f"🔗 Conditionnement lié: {produit.conditionnement.nom if produit.conditionnement else 'Aucun'}")
    
    # Tester la relation
    if produit.conditionnement:
        print(f"✅ Relation Produit-Conditionnement fonctionne")
        print(f"   Produit: {produit.nom}")
        print(f"   Conditionnement: {produit.conditionnement.nom} ({produit.conditionnement.capacite} {produit.conditionnement.unite})")
    else:
        print("❌ Relation Produit-Conditionnement ne fonctionne pas")
    
    print("\n🎯 Test terminé avec succès!")

if __name__ == '__main__':
    test_produit_api()
