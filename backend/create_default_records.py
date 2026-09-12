#!/usr/bin/env python
"""
Script pour créer les enregistrements par défaut nécessaires au système de pesée.
"""
import os
import sys
import django

# Ajouter le répertoire src au path Python
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth import get_user_model
from weighing.models import Camion, Chauffeur, Produit, Fournisseur
from sitesmgmt.models import Site
from pont_bascule.models import PontBascule

User = get_user_model()

def create_default_records():
    """Crée les enregistrements par défaut nécessaires."""
    print("🔧 Création des enregistrements par défaut...")
    print("=" * 60)
    
    # 1. Créer un site par défaut
    site, created = Site.objects.get_or_create(
        nom='Site Principal',
        defaults={
            'description': 'Site principal pour les opérations de pesée',
            'adresse': 'Adresse du site principal',
            'ville': 'Ville principale',
            'pays': 'Côte d\'Ivoire',
            'telephone': '+225 XX XX XX XX',
            'email': 'contact@site.com',
            'est_actif': True
        }
    )
    if created:
        print(f"✅ Site créé: {site.nom}")
    else:
        print(f"ℹ️  Site existant: {site.nom}")
    
    # 2. Créer un pont bascule par défaut
    pont_bascule, created = PontBascule.objects.get_or_create(
        nom='Pont Principal',
        defaults={
            'numero': 'PB-001',
            'site': site,
            'capacite_max': 50000.0,
            'precision': 0.1,
            'est_actif': True,
            'adresse_ip': '192.168.1.100',
            'port': 8080,
            'protocole': 'TCP',
            'fabricant': 'Mettler Toledo',
            'modele': 'IND780',
            'numero_serie': 'MT-001',
            'date_installation': '2024-01-01',
            'derniere_maintenance': '2024-01-01',
            'prochaine_maintenance': '2024-07-01'
        }
    )
    if created:
        print(f"✅ Pont bascule créé: {pont_bascule.nom}")
    else:
        print(f"ℹ️  Pont bascule existant: {pont_bascule.nom}")
    
    # 3. Créer un camion par défaut
    camion, created = Camion.objects.get_or_create(
        immatriculation='DEFAULT-001',
        defaults={
            'marque': 'MAN',
            'modele': 'TGM 26.440',
            'capacite': 26000.0,
            'proprietaire': 'PESACORE',
            'tare_theorique': 8000.0,
            'nombre_passages': 0
        }
    )
    if created:
        print(f"✅ Camion créé: {camion.immatriculation}")
    else:
        print(f"ℹ️  Camion existant: {camion.immatriculation}")
    
    # 4. Créer un chauffeur par défaut
    chauffeur, created = Chauffeur.objects.get_or_create(
        nom='Chauffeur',
        prenom='Par Défaut',
        defaults={
            'telephone': '+225 XX XX XX XX',
            'email': 'chauffeur@default.com',
            'numero_permis': 'PERM-001',
            'date_emission_permis': '2020-01-01',
            'date_expiration_permis': '2025-01-01',
            'est_actif': True
        }
    )
    if created:
        print(f"✅ Chauffeur créé: {chauffeur.nom} {chauffeur.prenom}")
    else:
        print(f"ℹ️  Chauffeur existant: {chauffeur.nom} {chauffeur.prenom}")
    
    # 5. Créer un produit par défaut
    produit, created = Produit.objects.get_or_create(
        code='PROD-001',
        defaults={
            'nom': 'Produit Par Défaut',
            'type': 'Produit agricole',
            'unite': 'kg',
            'qualite_requise': True,
            'prix_unitaire': 1000.0,
            'categorie': 'Produits agricoles',
            'description': 'Produit par défaut pour les tests',
            'est_actif': True
        }
    )
    if created:
        print(f"✅ Produit créé: {produit.nom}")
    else:
        print(f"ℹ️  Produit existant: {produit.nom}")
    
    # 6. Créer un fournisseur par défaut
    fournisseur, created = Fournisseur.objects.get_or_create(
        nom='Fournisseur Par Défaut',
        defaults={
            'code': 'FOUR-001',
            'adresse': 'Adresse du fournisseur',
            'ville': 'Ville du fournisseur',
            'pays': 'Côte d\'Ivoire',
            'telephone': '+225 XX XX XX XX',
            'email': 'fournisseur@default.com',
            'contact_principal': 'Contact Principal',
            'est_actif': True
        }
    )
    if created:
        print(f"✅ Fournisseur créé: {fournisseur.nom}")
    else:
        print(f"ℹ️  Fournisseur existant: {fournisseur.nom}")
    
    print("\n🎉 Enregistrements par défaut créés avec succès!")
    print(f"📋 Résumé:")
    print(f"   - Site: {site.nom} (ID: {site.id})")
    print(f"   - Pont bascule: {pont_bascule.nom} (ID: {pont_bascule.id})")
    print(f"   - Camion: {camion.immatriculation} (ID: {camion.id})")
    print(f"   - Chauffeur: {chauffeur.nom} {chauffeur.prenom} (ID: {chauffeur.id})")
    print(f"   - Produit: {produit.nom} (ID: {produit.id})")
    print(f"   - Fournisseur: {fournisseur.nom} (ID: {fournisseur.id})")

if __name__ == '__main__':
    create_default_records()
