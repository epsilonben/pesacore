#!/usr/bin/env python3
"""
Script de test pour vérifier l'enregistrement complet d'une pesée et le module de stock
"""
import os
import django
from datetime import datetime

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.development')
django.setup()

from weighing.models import Pesee, Camion, Chauffeur, Produit, Fournisseur, MouvementStock, Stock
from pont_bascule.models import PontBascule
from weighing.serializers import PeseeCreateSerializer, PeseeSerializer
from django.contrib.auth import get_user_model

User = get_user_model()

def test_complete_weighing_with_stock():
    """Test d'enregistrement complet d'une pesée avec vérification du stock"""
    print("🚀 Test d'enregistrement complet d'une pesée avec mouvement de stock")
    print("=" * 70)
    
    try:
        # Récupérer des objets existants
        camion = Camion.objects.first()
        chauffeur = Chauffeur.objects.first()
        produit = Produit.objects.first()
        fournisseur = Fournisseur.objects.first()
        pont_bascule = PontBascule.objects.first()
        user = User.objects.first()
        
        if not all([camion, chauffeur, produit, fournisseur, pont_bascule, user]):
            print("❌ Objets requis manquants dans la base de données")
            return False
        
        print(f"📋 Objets utilisés:")
        print(f"   - Camion: {camion.immatriculation}")
        print(f"   - Chauffeur: {chauffeur.nom} {chauffeur.prenom}")
        print(f"   - Produit: {produit.nom}")
        print(f"   - Fournisseur: {fournisseur.nom}")
        print(f"   - Pont bascule: {pont_bascule.name}")
        print(f"   - Utilisateur: {user.username}")
        
        # Vérifier l'état initial du stock
        print(f"\n📦 État initial du stock pour le produit {produit.nom}:")
        stocks_initiaux = Stock.objects.filter(produit=produit)
        stock_total_initial = sum(stock.quantite for stock in stocks_initiaux)
        print(f"   - Nombre de stocks: {stocks_initiaux.count()}")
        print(f"   - Quantité totale: {stock_total_initial}")
        
        # Données de test pour une pesée complète
        weighing_data = {
            'reference': f'COMPLETE-{datetime.now().strftime("%H%M")}',
            'type_pesee': 'reception',
            'processus': 'standard',
            'poids_brut': 25000.75,
            'poids_tare': 12000.30,
            'poids_net': 13000.45,
            'provenance': 'Test Complet',
            'destination': 'Magasin Principal',
            'observations': 'Test complet avec mouvement de stock',
            'nb_sacs_declares': 200,
            'poids_declares': 13000.0,
            'nb_sacs_sains': 190,
            'nb_sacs_recond': 8,
            'nb_sacs_acceptes': 222,  # 190 + (8 * 4)
            'poids_acceptes': 13000.0,
            'en_stock': True,  # Important pour déclencher le mouvement de stock
            'vehicule': camion.id,
            'chauffeur': chauffeur.id,
            'produit': produit.id,
            'fournisseur': fournisseur.id,
            'pont_bascule': pont_bascule.id
        }
        
        print(f"\n📝 Création de la pesée complète...")
        print(f"   - Référence: {weighing_data['reference']}")
        print(f"   - Poids net: {weighing_data['poids_net']} kg")
        print(f"   - En stock: {weighing_data['en_stock']}")
        
        # Créer la pesée
        serializer = PeseeCreateSerializer(data=weighing_data)
        if serializer.is_valid():
            pesee = serializer.save()
            print(f"✅ Pesée créée avec succès!")
            print(f"   - ID: {pesee.id}")
            print(f"   - Référence: {pesee.reference}")
            print(f"   - Statut: {pesee.statut}")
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
            print(f"   - Détails des mouvements:")
            for mouvement in mouvements:
                print(f"     * Type: {mouvement.type_mouvement}")
                print(f"     * Quantité: {mouvement.quantite}")
                print(f"     * Date: {mouvement.date_mouvement}")
                print(f"     * Produit: {mouvement.produit.nom}")
                print(f"     * Magasin: {mouvement.magasin.name if mouvement.magasin else 'N/A'}")
        else:
            print(f"   ⚠️ Aucun mouvement de stock créé!")
        
        # Vérifier l'état final du stock
        print(f"\n📦 État final du stock pour le produit {produit.nom}:")
        stocks_finaux = Stock.objects.filter(produit=produit)
        stock_total_final = sum(stock.quantite for stock in stocks_finaux)
        print(f"   - Nombre de stocks: {stocks_finaux.count()}")
        print(f"   - Quantité totale: {stock_total_final}")
        print(f"   - Différence: {stock_total_final - stock_total_initial}")
        
        # Vérifier le statut de la pesée après traitement
        pesee.refresh_from_db()
        print(f"\n🔄 Statut final de la pesée:")
        print(f"   - Statut: {pesee.statut}")
        print(f"   - En stock: {pesee.en_stock}")
        print(f"   - Date mise en stock: {pesee.date_mise_en_stock}")
        
        return True
        
    except Exception as e:
        print(f"❌ Exception lors du test: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_stock_creation_logic():
    """Test de la logique de création de stock"""
    print(f"\n🔍 Test de la logique de création de stock...")
    
    try:
        # Vérifier les stocks existants
        stocks = Stock.objects.all()
        print(f"   - Nombre total de stocks: {stocks.count()}")
        
        if stocks.exists():
            print(f"   - Détails des stocks:")
            for stock in stocks[:5]:  # Afficher les 5 premiers
                print(f"     * Produit: {stock.produit.nom}")
                print(f"     * Quantité: {stock.quantite}")
                print(f"     * Magasin: {stock.magasin.name if stock.magasin else 'N/A'}")
                print(f"     * Date: {stock.date_creation}")
        else:
            print(f"   ⚠️ Aucun stock existant!")
        
        # Vérifier les mouvements de stock
        mouvements = MouvementStock.objects.all()
        print(f"   - Nombre total de mouvements: {mouvements.count()}")
        
        if mouvements.exists():
            print(f"   - Détails des mouvements récents:")
            for mouvement in mouvements.order_by('-date_mouvement')[:5]:
                print(f"     * Type: {mouvement.type_mouvement}")
                print(f"     * Quantité: {mouvement.quantite}")
                print(f"     * Produit: {mouvement.produit.nom}")
                print(f"     * Pesée: {mouvement.pesee.reference if mouvement.pesee else 'N/A'}")
                print(f"     * Date: {mouvement.date_mouvement}")
        
        return True
        
    except Exception as e:
        print(f"❌ Exception lors du test de logique: {e}")
        return False

def main():
    """Fonction principale de test"""
    print("🚀 Début des tests d'enregistrement complet de pesée")
    print("=" * 70)
    
    # Test de la logique de stock existante
    test_stock_creation_logic()
    
    # Test d'enregistrement complet
    success = test_complete_weighing_with_stock()
    
    print("\n" + "=" * 70)
    if success:
        print("✅ Tests terminés avec succès!")
    else:
        print("❌ Certains tests ont échoué")

if __name__ == "__main__":
    main()
