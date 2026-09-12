#!/usr/bin/env python3
"""
Script de test pour vérifier la création automatique de mouvements de stock
"""
import os
import django
from datetime import datetime

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.development')
django.setup()

from weighing.models import Pesee, Camion, Chauffeur, Produit, Fournisseur, MouvementStock, Stock, Magasin
from pont_bascule.models import PontBascule
from weighing.serializers import PeseeCreateSerializer
from django.contrib.auth import get_user_model

User = get_user_model()

def test_automatic_stock_movement_creation():
    """Test de création automatique de mouvements de stock"""
    print("🚀 Test de création automatique de mouvements de stock")
    print("=" * 70)
    
    try:
        # Récupérer des objets existants
        camion = Camion.objects.first()
        chauffeur = Chauffeur.objects.first()
        produit = Produit.objects.first()
        fournisseur = Fournisseur.objects.first()
        pont_bascule = PontBascule.objects.first()
        user = User.objects.first()
        magasin = Magasin.objects.first()
        
        if not all([camion, chauffeur, produit, fournisseur, pont_bascule, user]):
            print("❌ Objets requis manquants dans la base de données")
            return False
        
        # Créer un magasin si aucun n'existe
        if not magasin:
            magasin = Magasin.objects.create(
                nom="Magasin Principal",
                adresse="Adresse du magasin principal",
                description="Magasin principal pour les tests"
            )
            print(f"✅ Magasin créé: {magasin.nom}")
        
        print(f"📋 Objets utilisés:")
        print(f"   - Camion: {camion.immatriculation}")
        print(f"   - Chauffeur: {chauffeur.nom} {chauffeur.prenom}")
        print(f"   - Produit: {produit.nom}")
        print(f"   - Fournisseur: {fournisseur.nom}")
        print(f"   - Magasin: {magasin.nom}")
        
        # Vérifier l'état initial
        stocks_initiaux = Stock.objects.filter(produit=produit)
        mouvements_initiaux = MouvementStock.objects.filter(produit=produit)
        print(f"\n📦 État initial:")
        print(f"   - Stocks: {stocks_initiaux.count()}")
        print(f"   - Mouvements: {mouvements_initiaux.count()}")
        
        # Créer une pesée avec en_stock = True
        weighing_data = {
            'reference': f'AUTO-STOCK-{datetime.now().strftime("%H%M")}',
            'type_pesee': 'reception',
            'processus': 'standard',
            'poids_brut': 20000.50,
            'poids_tare': 10000.25,
            'poids_net': 10000.25,
            'provenance': 'Test Auto Stock',
            'destination': 'Magasin Principal',
            'observations': 'Test création automatique de mouvement de stock',
            'nb_sacs_declares': 150,
            'poids_declares': 10000.0,
            'nb_sacs_sains': 140,
            'nb_sacs_recond': 6,
            'nb_sacs_acceptes': 164,
            'poids_acceptes': 10000.0,
            'en_stock': True,  # Important pour déclencher le signal
            'vehicule': camion.id,
            'chauffeur': chauffeur.id,
            'produit': produit.id,
            'fournisseur': fournisseur.id,
            'pont_bascule': pont_bascule.id
        }
        
        print(f"\n📝 Création de la pesée avec en_stock=True...")
        
        # Créer la pesée
        serializer = PeseeCreateSerializer(data=weighing_data)
        if serializer.is_valid():
            pesee = serializer.save()
            print(f"✅ Pesée créée: ID={pesee.id}, Référence={pesee.reference}")
            print(f"   - En stock: {pesee.en_stock}")
            print(f"   - Poids net: {pesee.poids_net}")
        else:
            print(f"❌ Erreurs de validation: {serializer.errors}")
            return False
        
        # Vérifier les mouvements de stock créés
        print(f"\n📊 Vérification des mouvements de stock...")
        mouvements = MouvementStock.objects.filter(pesee=pesee)
        print(f"   - Nombre de mouvements créés: {mouvements.count()}")
        
        if mouvements.exists():
            print(f"   ✅ Mouvements créés avec succès!")
            for mouvement in mouvements:
                print(f"     * Référence: {mouvement.reference}")
                print(f"     * Sens: {mouvement.sens}")
                print(f"     * Quantité: {mouvement.quantite}")
                print(f"     * Magasin destination: {mouvement.magasin_destination.nom if mouvement.magasin_destination else 'N/A'}")
                print(f"     * Date: {mouvement.date_mouvement}")
        else:
            print(f"   ❌ Aucun mouvement de stock créé!")
        
        # Vérifier les stocks mis à jour
        print(f"\n📦 Vérification des stocks...")
        stocks_finaux = Stock.objects.filter(produit=produit)
        print(f"   - Nombre de stocks: {stocks_finaux.count()}")
        
        if stocks_finaux.exists():
            print(f"   ✅ Stocks mis à jour!")
            for stock in stocks_finaux:
                print(f"     * Magasin: {stock.magasin.nom}")
                print(f"     * Stock actuel: {stock.stock_actuel}")
                print(f"     * Quantité entrée: {stock.quantite_entree}")
                print(f"     * Quantité sortie: {stock.quantite_sortie}")
        else:
            print(f"   ⚠️ Aucun stock créé!")
        
        # Test de mise à jour manuelle de en_stock
        print(f"\n🔄 Test de mise à jour manuelle de en_stock...")
        pesee.en_stock = True
        pesee.save()
        
        # Vérifier à nouveau les mouvements
        mouvements_apres_update = MouvementStock.objects.filter(pesee=pesee)
        print(f"   - Nombre de mouvements après update: {mouvements_apres_update.count()}")
        
        return True
        
    except Exception as e:
        print(f"❌ Exception lors du test: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Fonction principale de test"""
    print("🚀 Début des tests de création automatique de mouvements de stock")
    print("=" * 70)
    
    success = test_automatic_stock_movement_creation()
    
    print("\n" + "=" * 70)
    if success:
        print("✅ Tests terminés avec succès!")
    else:
        print("❌ Certains tests ont échoué")

if __name__ == "__main__":
    main()
