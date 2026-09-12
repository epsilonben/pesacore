#!/usr/bin/env python
"""
Script pour charger les données de base qui fonctionnent.
"""
import os
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.dev')
django.setup()

from django.core.management import call_command

def load_basic_data():
    """Charge les données de base qui fonctionnent."""
    
    # Données déjà chargées avec succès
    print("✅ Données déjà chargées :")
    print("   - Tenant et Sites (sitesmgmt)")
    print("   - Transporteurs")
    print("   - Conditionnements")
    
    # Créer quelques données simples directement
    from weighing.models import Fournisseur, Client, Exportateur, Produit, PontBascule, Camion, Remorque, Chauffeur
    
    print("\n🔧 Création de données simples...")
    
    # Fournisseurs
    try:
        Fournisseur.objects.get_or_create(
            nom="Cargill Côte d'Ivoire",
            defaults={
                'adresse': 'Zone Industrielle, Yamoussoukro',
                'telephone': '+225 30 64 11 22 33',
                'email': 'contact@cargill.ci',
                'statut': 'ACTIF'
            }
        )
        print("✅ Fournisseur Cargill créé")
    except Exception as e:
        print(f"❌ Erreur Fournisseur: {e}")
    
    # Clients
    try:
        Client.objects.get_or_create(
            nom="Nestlé Côte d'Ivoire",
            defaults={
                'adresse': 'Zone 4, Marcory, Abidjan',
                'telephone': '+225 27 22 44 55 66',
                'email': 'contact@nestle.ci',
                'statut': 'ACTIF'
            }
        )
        print("✅ Client Nestlé créé")
    except Exception as e:
        print(f"❌ Erreur Client: {e}")
    
    # Exportateurs
    try:
        Exportateur.objects.get_or_create(
            nom="Export Cacao Côte d'Ivoire",
            defaults={
                'adresse': 'Port d\'Abidjan, Terminal Cacao',
                'telephone': '+225 27 22 66 77 88',
                'email': 'contact@ecci.ci',
                'statut': 'ACTIF'
            }
        )
        print("✅ Exportateur Cacao créé")
    except Exception as e:
        print(f"❌ Erreur Exportateur: {e}")
    
    # Produits
    try:
        from weighing.models import Conditionnement
        conditionnement = Conditionnement.objects.first()
        if conditionnement:
            Produit.objects.get_or_create(
                nom="Fèves de Cacao",
                defaults={
                    'type': 'AGRICOLE',
                    'description': 'Fèves de cacao brutes de qualité supérieure',
                    'conditionnement': conditionnement,
                    'statut': 'ACTIF'
                }
            )
            print("✅ Produit Cacao créé")
    except Exception as e:
        print(f"❌ Erreur Produit: {e}")
    
    # Ponts bascules
    try:
        PontBascule.objects.get_or_create(
            code="PB_YAKRO_01",
            defaults={
                'type': 'ROUTIER',
                'capacite_max': 100000.0,
                'precision': 0.1,
                'adresse': 'Zone Industrielle, Yamoussoukro',
                'statut': 'ACTIF'
            }
        )
        print("✅ Pont Bascule Yamoussoukro créé")
    except Exception as e:
        print(f"❌ Erreur Pont Bascule: {e}")
    
    # Camions
    try:
        Camion.objects.get_or_create(
            immatriculation="CI-1234-AB",
            defaults={
                'marque': 'Mercedes-Benz',
                'capacite': 25000.0,
                'statut': 'ACTIF'
            }
        )
        print("✅ Camion Mercedes créé")
    except Exception as e:
        print(f"❌ Erreur Camion: {e}")
    
    # Remorques
    try:
        Remorque.objects.get_or_create(
            immatriculation="CI-REMO-001",
            defaults={
                'type': 'FRIGORIFIQUE',
                'capacite': 25000.0,
                'longueur': 13.6,
                'largeur': 2.55,
                'hauteur': 2.7,
                'statut': 'ACTIF'
            }
        )
        print("✅ Remorque Frigorifique créée")
    except Exception as e:
        print(f"❌ Erreur Remorque: {e}")
    
    # Chauffeurs
    try:
        Chauffeur.objects.get_or_create(
            numero_permis="CI-2020-001234",
            defaults={
                'nom': 'Kouassi Jean',
                'telephone': '+225 07 01 23 45 67',
                'email': 'kouassi.jean@email.ci',
                'adresse': 'Yamoussoukro, Côte d\'Ivoire',
                'statut': 'ACTIF'
            }
        )
        print("✅ Chauffeur Kouassi créé")
    except Exception as e:
        print(f"❌ Erreur Chauffeur: {e}")
    
    print("\n🎉 Chargement des données de base terminé !")

if __name__ == '__main__':
    load_basic_data()
