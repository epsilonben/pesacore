#!/usr/bin/env python3
"""
Script de test pour vérifier la génération de données.
Usage: python test_data_generation.py
"""

import os
import sys
import django
from django.db.models import Count
from decimal import Decimal

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from weighing.models import Pesee, Produit, Chauffeur, Client, Fournisseur, Transporteur, Exportateur, Vehicule, Remorque, StatutPesee, TypeProduit

def test_data_generation():
    """Teste la génération de données."""
    print("=== TEST DE LA GÉNÉRATION DE DONNÉES ===")
    print()
    
    # Compter les pesées
    total_pesees = Pesee.objects.count()
    print(f"📊 Total des pesées: {total_pesees}")
    
    if total_pesees == 0:
        print("❌ Aucune pesée trouvée. Exécutez d'abord la génération de données.")
        return False
    
    # Vérifier la répartition par statut
    print("\n📈 Répartition par statut:")
    for statut, label in StatutPesee.choices:
        count = Pesee.objects.filter(statut=statut).count()
        if count > 0:
            percentage = (count / total_pesees) * 100
            print(f"  {label}: {count} ({percentage:.1f}%)")
    
    # Vérifier la répartition par type de produit
    print("\n🌾 Répartition par type de produit:")
    for type_prod, label in TypeProduit.choices:
        count = Pesee.objects.filter(produit__type=type_prod).count()
        if count > 0:
            percentage = (count / total_pesees) * 100
            print(f"  {label}: {count} ({percentage:.1f}%)")
    
    # Vérifier les relations
    print("\n🔗 Vérification des relations:")
    
    # Produits
    produits_count = Produit.objects.count()
    print(f"  Produits: {produits_count}")
    
    # Chauffeurs
    chauffeurs_count = Chauffeur.objects.count()
    print(f"  Chauffeurs: {chauffeurs_count}")
    
    # Clients
    clients_count = Client.objects.count()
    print(f"  Clients: {clients_count}")
    
    # Fournisseurs
    fournisseurs_count = Fournisseur.objects.count()
    print(f"  Fournisseurs: {fournisseurs_count}")
    
    # Transporteurs
    transporteurs_count = Transporteur.objects.count()
    print(f"  Transporteurs: {transporteurs_count}")
    
    # Exportateurs
    exportateurs_count = Exportateur.objects.count()
    print(f"  Exportateurs: {exportateurs_count}")
    
    # Véhicules
    vehicules_count = Vehicule.objects.count()
    print(f"  Véhicules: {vehicules_count}")
    
    # Remorques
    remorques_count = Remorque.objects.count()
    print(f"  Remorques: {remorques_count}")
    
    # Vérifier quelques pesées spécifiques
    print("\n🔍 Exemples de pesées:")
    sample_pesees = Pesee.objects.select_related(
        'produit', 'chauffeur', 'client', 'fournisseur', 'transporteur', 'exportateur', 'vehicule', 'remorque'
    )[:5]
    
    for pesee in sample_pesees:
        print(f"  {pesee.référence}: {pesee.produit.nom} - {pesee.statut} - {pesee.poids_brut}kg")
    
    # Vérifier les poids
    print("\n⚖️ Vérification des poids:")
    pesees_avec_poids = Pesee.objects.filter(
        poids_brut__isnull=False,
        poids_tare__isnull=False,
        poids_net__isnull=False
    )
    
    if pesees_avec_poids.exists():
        poids_brut_moyen = pesees_avec_poids.aggregate(
            avg_brut=models.Avg('poids_brut')
        )['avg_brut']
        poids_net_moyen = pesees_avec_poids.aggregate(
            avg_net=models.Avg('poids_net')
        )['avg_net']
        
        print(f"  Poids brut moyen: {poids_brut_moyen:.2f} kg")
        print(f"  Poids net moyen: {poids_net_moyen:.2f} kg")
    
    # Vérifier les dates
    print("\n📅 Vérification des dates:")
    pesees_recentes = Pesee.objects.filter(
        date_heure__gte=timezone.now() - timezone.timedelta(days=30)
    ).count()
    print(f"  Pesées des 30 derniers jours: {pesees_recentes}")
    
    pesees_anciennes = Pesee.objects.filter(
        date_heure__lt=timezone.now() - timezone.timedelta(days=30)
    ).count()
    print(f"  Pesées plus anciennes: {pesees_anciennes}")
    
    print("\n✅ Test terminé avec succès!")
    return True

if __name__ == '__main__':
    try:
        from django.utils import timezone
        from django.db import models
        test_data_generation()
    except ImportError as e:
        print(f"❌ Erreur d'import: {e}")
        print("Assurez-vous que Django est correctement configuré.")
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")
