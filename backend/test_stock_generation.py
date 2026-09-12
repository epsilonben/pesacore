#!/usr/bin/env python
"""
Script de test pour la génération de stocks à partir des pesées.
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.core.management import call_command
from weighing.models import Pesee, Stock, MouvementStock, Magasin, Produit, StatutPesee
from django.db.models import Count, Sum

def test_stock_generation():
    """Test la génération de stocks."""
    print("🧪 Test de génération de stocks à partir des pesées")
    print("=" * 60)
    
    # 1. Vérifier les pesées complètes
    pesees_completes = Pesee.objects.filter(
        statut=StatutPesee.COMPLETEE,
        poids_net__gt=0,
        produit__isnull=False
    )
    
    print(f"📊 Pesées complètes trouvées: {pesees_completes.count()}")
    
    if pesees_completes.count() == 0:
        print("⚠️  Aucune pesée complète trouvée - création de données de test")
        create_test_data()
        pesees_completes = Pesee.objects.filter(
            statut=StatutPesee.COMPLETEE,
            poids_net__gt=0,
            produit__isnull=False
        )
    
    # 2. Vérifier les stocks existants
    stocks_existants = Stock.objects.count()
    mouvements_existants = MouvementStock.objects.count()
    
    print(f"📦 Stocks existants: {stocks_existants}")
    print(f"🔄 Mouvements existants: {mouvements_existants}")
    
    # 3. Exécuter la génération en mode simulation
    print("\n🔍 Exécution en mode simulation...")
    try:
        call_command('generate_stock_from_pesees', '--dry-run')
        print("✅ Simulation réussie")
    except Exception as e:
        print(f"❌ Erreur lors de la simulation: {e}")
        return False
    
    # 4. Exécuter la génération réelle
    print("\n🚀 Exécution réelle...")
    try:
        call_command('generate_stock_from_pesees', '--force')
        print("✅ Génération réussie")
    except Exception as e:
        print(f"❌ Erreur lors de la génération: {e}")
        return False
    
    # 5. Vérifier les résultats
    nouveaux_stocks = Stock.objects.count()
    nouveaux_mouvements = MouvementStock.objects.count()
    
    print(f"\n📊 Résultats:")
    print(f"📦 Nouveaux stocks: {nouveaux_stocks - stocks_existants}")
    print(f"🔄 Nouveaux mouvements: {nouveaux_mouvements - mouvements_existants}")
    
    # 6. Afficher quelques exemples
    print(f"\n📋 Exemples de stocks créés:")
    for stock in Stock.objects.all()[:5]:
        print(f"  - {stock.produit.nom} dans {stock.magasin.nom}: {stock.stock_actuel} kg")
    
    print(f"\n📋 Exemples de mouvements créés:")
    for mouvement in MouvementStock.objects.all()[:5]:
        print(f"  - {mouvement.reference}: {mouvement.quantite} kg de {mouvement.produit.nom}")
    
    return True

def create_test_data():
    """Crée des données de test si nécessaire."""
    from django.contrib.auth import get_user_model
    from sitesmgmt.models import Site
    
    User = get_user_model()
    
    # Créer un site de test
    site, created = Site.objects.get_or_create(
        nom='Site de Test',
        defaults={'description': 'Site pour les tests'}
    )
    
    # Créer un magasin de test
    magasin, created = Magasin.objects.get_or_create(
        nom='Magasin de Test',
        defaults={
            'code': 'TEST-001',
            'type_magasin': 'MAGASIN',
            'adresse': 'Adresse de test',
            'ville': 'Ville de test',
            'site': site,
            'est_operational': True,
            'statut': 'ACTIF'
        }
    )
    
    # Créer des produits de test
    produits_data = [
        {'nom': 'Café Arabica', 'code': 'CAF-001', 'type': 'Café'},
        {'nom': 'Café Robusta', 'code': 'CAF-002', 'type': 'Café'},
        {'nom': 'Cacao', 'code': 'CAC-001', 'type': 'Cacao'},
    ]
    
    produits = []
    for data in produits_data:
        produit, created = Produit.objects.get_or_create(
            code=data['code'],
            defaults={
                'nom': data['nom'],
                'type': data['type'],
                'unite': 'kg',
                'qualite_requise': True,
                'prix_unitaire': 1000.0,
                'categorie': 'Produits agricoles'
            }
        )
        produits.append(produit)
    
    # Créer des pesées de test
    for i in range(5):
        pesee = Pesee.objects.create(
            reference=f'TEST-{i+1:03d}',
            statut=StatutPesee.COMPLETEE,
            poids_brut=1000.0 + i * 100,
            poids_tare=100.0 + i * 10,
            poids_net=900.0 + i * 90,
            produit=produits[i % len(produits)],
            magasin=magasin,
            site=site
        )
        pesee.calculer_poids_net()
    
    print(f"✅ Données de test créées: {Pesee.objects.filter(reference__startswith='TEST').count()} pesées")

if __name__ == '__main__':
    success = test_stock_generation()
    if success:
        print("\n🎉 Test terminé avec succès!")
    else:
        print("\n❌ Test échoué!")
        sys.exit(1)
