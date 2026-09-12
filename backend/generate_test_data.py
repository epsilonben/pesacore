#!/usr/bin/env python3
"""
Script de génération de données de test pour le système de pesée.
Génère plus de 100 pesées avec des données réalistes liées aux entités existantes.
"""

import os
import sys
import django
from datetime import datetime, timedelta
import random
from decimal import Decimal

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth import get_user_model
from weighing.models import (
    Pesee, Produit, Chauffeur, Client, Fournisseur, Transporteur, 
    Exportateur, Vehicule, Remorque, Site, StatutPesee, TypeProduit
)
from sitesmgmt.models import Site as SiteModel

User = get_user_model()

# Données de test
PRODUITS_DATA = [
    {'nom': 'Produit Premium', 'type': TypeProduit.ANACARDE, 'categorie': 'Noix', 'poids_moyen': 25.5},
    {'nom': 'Coton Bio', 'type': TypeProduit.COTON, 'categorie': 'Textile', 'poids_moyen': 50.0},
    {'nom': 'Karité Pur', 'type': TypeProduit.KARITE, 'categorie': 'Cosmétique', 'poids_moyen': 30.0},
    {'nom': 'Arachide Grillée', 'type': TypeProduit.ARACHIDE, 'categorie': 'Noix', 'poids_moyen': 40.0},
    {'nom': 'Café Arabica', 'type': TypeProduit.CAFE, 'categorie': 'Boisson', 'poids_moyen': 60.0},
    {'nom': 'Cacao Fino', 'type': TypeProduit.CACAO, 'categorie': 'Chocolat', 'poids_moyen': 35.0},
    {'nom': 'Blé Tendre', 'type': TypeProduit.BLE_TENDRE, 'categorie': 'Céréale', 'poids_moyen': 45.0},
    {'nom': 'Maïs Jaune', 'type': TypeProduit.MAIS, 'categorie': 'Céréale', 'poids_moyen': 55.0},
    {'nom': 'Orge Maltée', 'type': TypeProduit.ORGE, 'categorie': 'Céréale', 'poids_moyen': 50.0},
    {'nom': 'Soja Bio', 'type': TypeProduit.SOJA, 'categorie': 'Légumineuse', 'poids_moyen': 42.0},
]

CHAUFFEURS_DATA = [
    {'nom': 'Moussa Traoré', 'prenom': 'Moussa', 'telephone': '+22370123456', 'permis': 'A1234567'},
    {'nom': 'Fatoumata Diallo', 'prenom': 'Fatoumata', 'telephone': '+22370123457', 'permis': 'A1234568'},
    {'nom': 'Ibrahim Keita', 'prenom': 'Ibrahim', 'telephone': '+22370123458', 'permis': 'A1234569'},
    {'nom': 'Aminata Coulibaly', 'prenom': 'Aminata', 'telephone': '+22370123459', 'permis': 'A1234570'},
    {'nom': 'Boubacar Sangaré', 'prenom': 'Boubacar', 'telephone': '+22370123460', 'permis': 'A1234571'},
    {'nom': 'Mariam Diarra', 'prenom': 'Mariam', 'telephone': '+22370123461', 'permis': 'A1234572'},
    {'nom': 'Sékou Konaté', 'prenom': 'Sékou', 'telephone': '+22370123462', 'permis': 'A1234573'},
    {'nom': 'Aïcha Ouattara', 'prenom': 'Aïcha', 'telephone': '+22370123463', 'permis': 'A1234574'},
]

CLIENTS_DATA = [
    {'nom': 'Coopérative Agro Mali', 'adresse': 'Bamako, Mali', 'telephone': '+22320123456'},
    {'nom': 'Export Coton SA', 'adresse': 'Sikasso, Mali', 'telephone': '+22320123457'},
    {'nom': 'Karité Plus', 'adresse': 'Koutiala, Mali', 'telephone': '+22320123458'},
    {'nom': 'Arachide Export', 'adresse': 'Ségou, Mali', 'telephone': '+22320123459'},
    {'nom': 'Café du Mali', 'adresse': 'Kita, Mali', 'telephone': '+22320123460'},
    {'nom': 'Cacao Mali', 'adresse': 'Bougouni, Mali', 'telephone': '+22320123461'},
    {'nom': 'Céréales Mali', 'adresse': 'Mopti, Mali', 'telephone': '+22320123462'},
    {'nom': 'Agro Export', 'adresse': 'Kayes, Mali', 'telephone': '+22320123463'},
]

FOURNISSEURS_DATA = [
    {'nom': 'Ferme Agricole', 'adresse': 'Koutiala, Mali', 'telephone': '+22330123456'},
    {'nom': 'Cotonniers Unis', 'adresse': 'Sikasso, Mali', 'telephone': '+22330123457'},
    {'nom': 'Karité Nature', 'adresse': 'Bougouni, Mali', 'telephone': '+22330123458'},
    {'nom': 'Arachide Bio', 'adresse': 'Ségou, Mali', 'telephone': '+22330123459'},
    {'nom': 'Caféiers Mali', 'adresse': 'Kita, Mali', 'telephone': '+22330123460'},
    {'nom': 'Cacaoyers Unis', 'adresse': 'Bougouni, Mali', 'telephone': '+22330123461'},
    {'nom': 'Céréaliers Mali', 'adresse': 'Mopti, Mali', 'telephone': '+22330123462'},
    {'nom': 'Agro Producteurs', 'adresse': 'Kayes, Mali', 'telephone': '+22330123463'},
]

TRANSPORTEURS_DATA = [
    {'nom': 'Transport Mali Express', 'adresse': 'Bamako, Mali', 'telephone': '+22340123456'},
    {'nom': 'Logistique Plus', 'adresse': 'Sikasso, Mali', 'telephone': '+22340123457'},
    {'nom': 'Transport Rapide', 'adresse': 'Koutiala, Mali', 'telephone': '+22340123458'},
    {'nom': 'Fret Mali', 'adresse': 'Ségou, Mali', 'telephone': '+22340123459'},
    {'nom': 'Transport Cargo', 'adresse': 'Kita, Mali', 'telephone': '+22340123460'},
    {'nom': 'Logistique Express', 'adresse': 'Bougouni, Mali', 'telephone': '+22340123461'},
    {'nom': 'Transport Pro', 'adresse': 'Mopti, Mali', 'telephone': '+22340123462'},
    {'nom': 'Fret Express', 'adresse': 'Kayes, Mali', 'telephone': '+22340123463'},
]

EXPORTATEURS_DATA = [
    {'nom': 'Export Mali SA', 'adresse': 'Bamako, Mali', 'telephone': '+22350123456'},
    {'nom': 'International Trade', 'adresse': 'Sikasso, Mali', 'telephone': '+22350123457'},
    {'nom': 'Global Export', 'adresse': 'Koutiala, Mali', 'telephone': '+22350123458'},
    {'nom': 'Export Plus', 'adresse': 'Ségou, Mali', 'telephone': '+22350123459'},
    {'nom': 'World Trade', 'adresse': 'Kita, Mali', 'telephone': '+22350123460'},
    {'nom': 'Export Pro', 'adresse': 'Bougouni, Mali', 'telephone': '+22350123461'},
    {'nom': 'International Plus', 'adresse': 'Mopti, Mali', 'telephone': '+22350123462'},
    {'nom': 'Global Trade', 'adresse': 'Kayes, Mali', 'telephone': '+22350123463'},
]

VEHICULES_DATA = [
    {'immatriculation': 'ML-2024-001', 'marque': 'Mercedes', 'modele': 'Actros', 'capacite': 25000},
    {'immatriculation': 'ML-2024-002', 'marque': 'Volvo', 'modele': 'FH16', 'capacite': 26000},
    {'immatriculation': 'ML-2024-003', 'marque': 'Scania', 'modele': 'R500', 'capacite': 24000},
    {'immatriculation': 'ML-2024-004', 'marque': 'MAN', 'modele': 'TGX', 'capacite': 23000},
    {'immatriculation': 'ML-2024-005', 'marque': 'Iveco', 'modele': 'Stralis', 'capacite': 22000},
    {'immatriculation': 'ML-2024-006', 'marque': 'Renault', 'modele': 'T480', 'capacite': 21000},
    {'immatriculation': 'ML-2024-007', 'marque': 'DAF', 'modele': 'XF', 'capacite': 25000},
    {'immatriculation': 'ML-2024-008', 'marque': 'Mercedes', 'modele': 'Arocs', 'capacite': 24000},
]

REMORQUES_DATA = [
    {'immatriculation': 'ML-R-001', 'marque': 'Krone', 'capacite': 25000},
    {'immatriculation': 'ML-R-002', 'marque': 'Schmitz', 'capacite': 24000},
    {'immatriculation': 'ML-R-003', 'marque': 'Kögel', 'capacite': 23000},
    {'immatriculation': 'ML-R-004', 'marque': 'Krone', 'capacite': 25000},
    {'immatriculation': 'ML-R-005', 'marque': 'Schmitz', 'capacite': 24000},
    {'immatriculation': 'ML-R-006', 'marque': 'Kögel', 'capacite': 23000},
    {'immatriculation': 'ML-R-007', 'marque': 'Krone', 'capacite': 25000},
    {'immatriculation': 'ML-R-008', 'marque': 'Schmitz', 'capacite': 24000},
]

PROVENANCES = [
    'Bamako, Mali', 'Sikasso, Mali', 'Koutiala, Mali', 'Ségou, Mali',
    'Kita, Mali', 'Bougouni, Mali', 'Mopti, Mali', 'Kayes, Mali',
    'Bobo-Dioulasso, Burkina Faso', 'Ouagadougou, Burkina Faso',
    'Abidjan, Côte d\'Ivoire', 'Dakar, Sénégal'
]

DESTINATIONS = [
    'Port de Dakar, Sénégal', 'Port d\'Abidjan, Côte d\'Ivoire', 
    'Port de Lomé, Togo', 'Port de Cotonou, Bénin',
    'Aéroport de Bamako, Mali', 'Aéroport de Dakar, Sénégal',
    'Usine de transformation, Bamako', 'Entrepôt central, Sikasso'
]

OBSERVATIONS = [
    'Produit de bonne qualité', 'Emballage en bon état', 'Température normale',
    'Humidité contrôlée', 'Produit conforme aux standards', 'Livraison ponctuelle',
    'Produit légèrement humide', 'Emballage endommagé', 'Produit de qualité moyenne',
    'Contrôle qualité effectué', 'Produit conforme', 'Livraison retardée'
]

def create_or_get_objects():
    """Crée ou récupère les objets nécessaires pour les pesées."""
    print("Création/récupération des objets de base...")
    
    # Récupérer ou créer un utilisateur
    user, created = User.objects.get_or_create(
        username='admin',
        defaults={
            'email': 'admin@example.com',
            'first_name': 'Admin',
            'last_name': 'User',
            'is_staff': True,
            'is_superuser': True
        }
    )
    if created:
        user.set_password('admin123')
        user.save()
    
    # Récupérer ou créer un site
    site, created = SiteModel.objects.get_or_create(
        name='Site Principal',
        defaults={
            'description': 'Site principal de pesée',
            'address': 'Bamako, Mali'
        }
    )
    
    # Créer les produits
    produits = []
    for prod_data in PRODUITS_DATA:
        produit, created = Produit.objects.get_or_create(
            nom=prod_data['nom'],
            defaults={
                'type': prod_data['type'],
                'categorie': prod_data['categorie'],
                'poids_moyen': prod_data['poids_moyen'],
                'unite': 'kg',
                'qualite_requise': random.choice([True, False]),
                'prix_unitaire': Decimal(str(random.uniform(500, 2000))),
                'statut': 'actif'
            }
        )
        produits.append(produit)
    
    # Créer les chauffeurs
    chauffeurs = []
    for chauff_data in CHAUFFEURS_DATA:
        chauffeur, created = Chauffeur.objects.get_or_create(
            nom=chauff_data['nom'],
            defaults={
                'prenom': chauff_data['prenom'],
                'telephone': chauff_data['telephone'],
                'permis': chauff_data['permis'],
                'date_naissance': datetime.now().date() - timedelta(days=random.randint(20*365, 50*365)),
                'adresse': f"Adresse {chauff_data['nom']}, Mali"
            }
        )
        chauffeurs.append(chauffeur)
    
    # Créer les clients
    clients = []
    for client_data in CLIENTS_DATA:
        client, created = Client.objects.get_or_create(
            nom=client_data['nom'],
            defaults={
                'adresse': client_data['adresse'],
                'telephone': client_data['telephone'],
                'email': f"contact@{client_data['nom'].lower().replace(' ', '')}.com"
            }
        )
        clients.append(client)
    
    # Créer les fournisseurs
    fournisseurs = []
    for fourn_data in FOURNISSEURS_DATA:
        fournisseur, created = Fournisseur.objects.get_or_create(
            nom=fourn_data['nom'],
            defaults={
                'adresse': fourn_data['adresse'],
                'telephone': fourn_data['telephone'],
                'email': f"contact@{fourn_data['nom'].lower().replace(' ', '')}.com"
            }
        )
        fournisseurs.append(fournisseur)
    
    # Créer les transporteurs
    transporteurs = []
    for transp_data in TRANSPORTEURS_DATA:
        transporteur, created = Transporteur.objects.get_or_create(
            nom=transp_data['nom'],
            defaults={
                'adresse': transp_data['adresse'],
                'telephone': transp_data['telephone'],
                'email': f"contact@{transp_data['nom'].lower().replace(' ', '')}.com"
            }
        )
        transporteurs.append(transporteur)
    
    # Créer les exportateurs
    exportateurs = []
    for exp_data in EXPORTATEURS_DATA:
        exportateur, created = Exportateur.objects.get_or_create(
            nom=exp_data['nom'],
            defaults={
                'adresse': exp_data['adresse'],
                'telephone': exp_data['telephone'],
                'email': f"contact@{exp_data['nom'].lower().replace(' ', '')}.com"
            }
        )
        exportateurs.append(exportateur)
    
    # Créer les véhicules
    vehicules = []
    for veh_data in VEHICULES_DATA:
        vehicule, created = Vehicule.objects.get_or_create(
            immatriculation=veh_data['immatriculation'],
            defaults={
                'marque': veh_data['marque'],
                'modele': veh_data['modele'],
                'capacite': veh_data['capacite'],
                'statut': 'actif'
            }
        )
        vehicules.append(vehicule)
    
    # Créer les remorques
    remorques = []
    for rem_data in REMORQUES_DATA:
        remorque, created = Remorque.objects.get_or_create(
            immatriculation=rem_data['immatriculation'],
            defaults={
                'marque': rem_data['marque'],
                'capacite': rem_data['capacite'],
                'statut': 'actif'
            }
        )
        remorques.append(remorque)
    
    return {
        'user': user,
        'site': site,
        'produits': produits,
        'chauffeurs': chauffeurs,
        'clients': clients,
        'fournisseurs': fournisseurs,
        'transporteurs': transporteurs,
        'exportateurs': exportateurs,
        'vehicules': vehicules,
        'remorques': remorques
    }

def generate_reference():
    """Génère une référence unique pour une pesée."""
    year = datetime.now().year
    month = datetime.now().month
    day = datetime.now().day
    random_num = random.randint(1000, 9999)
    return f"P{year}{month:02d}{day:02d}{random_num}"

def generate_pesee_data(obj_dict, index):
    """Génère les données pour une pesée."""
    # Date aléatoire dans les 6 derniers mois
    start_date = datetime.now() - timedelta(days=180)
    random_days = random.randint(0, 180)
    pesee_date = start_date + timedelta(days=random_days)
    
    # Heures aléatoires dans la journée
    heure_entree = pesee_date.replace(
        hour=random.randint(6, 18),
        minute=random.randint(0, 59),
        second=random.randint(0, 59)
    )
    
    # Heure de sortie (1-4 heures après l'entrée)
    heure_sortie = heure_entree + timedelta(hours=random.randint(1, 4))
    
    # Poids réalistes
    poids_brut = Decimal(str(random.uniform(15000, 25000)))
    poids_tare = Decimal(str(random.uniform(8000, 12000)))
    poids_net = poids_brut - poids_tare
    
    # Statut avec distribution réaliste
    statut_weights = {
        StatutPesee.COMPLETEE: 0.6,  # 60% complétées
        StatutPesee.REFOULEE: 0.15,  # 15% refoulées
        StatutPesee.EN_COURS: 0.1,   # 10% en cours
        StatutPesee.TARE_ENREGISTREE: 0.08,  # 8% tare enregistrée
        StatutPesee.BRUT_ENREGISTRE: 0.05,   # 5% brut enregistré
        StatutPesee.EN_ATTENTE_TARE: 0.02,   # 2% en attente tare
    }
    
    statut = random.choices(
        list(statut_weights.keys()),
        weights=list(statut_weights.values())
    )[0]
    
    # Type de pesée
    type_pesee = random.choice(['reception', 'expedition', 'transfert'])
    
    return {
        'référence': generate_reference(),
        'date_heure': pesee_date,
        'statut': statut,
        'poids_brut': poids_brut,
        'poids_tare': poids_tare if statut in [StatutPesee.TARE_ENREGISTREE, StatutPesee.COMPLETEE] else None,
        'poids_net': poids_net if statut in [StatutPesee.TARE_ENREGISTREE, StatutPesee.COMPLETEE] else None,
        'heure_entrée': heure_entree.time(),
        'heure_sortie': heure_sortie.time() if statut in [StatutPesee.COMPLETEE, StatutPesee.REFOULEE] else None,
        'type_pesee': type_pesee,
        'provenance': random.choice(PROVENANCES),
        'destination': random.choice(DESTINATIONS),
        'connaissement': f"CONN{random.randint(100000, 999999)}",
        'observations': random.choice(OBSERVATIONS),
        'observations_finales': random.choice(OBSERVATIONS) if statut in [StatutPesee.COMPLETEE, StatutPesee.REFOULEE] else '',
        'durée_totale': heure_sortie - heure_entree if statut in [StatutPesee.COMPLETEE, StatutPesee.REFOULEE] else None,
        'agent_premiere_pesee': obj_dict['user'],
        'agent_deuxieme_pesee': obj_dict['user'] if statut in [StatutPesee.TARE_ENREGISTREE, StatutPesee.COMPLETEE] else None,
        'produit': random.choice(obj_dict['produits']),
        'chauffeur': random.choice(obj_dict['chauffeurs']),
        'client': random.choice(obj_dict['clients']),
        'fournisseur': random.choice(obj_dict['fournisseurs']),
        'transporteur': random.choice(obj_dict['transporteurs']),
        'exportateur': random.choice(obj_dict['exportateurs']),
        'vehicule': random.choice(obj_dict['vehicules']),
        'remorque': random.choice(obj_dict['remorques']),
        'site': obj_dict['site'],
    }

def main():
    """Fonction principale pour générer les données de test."""
    print("=== GÉNÉRATION DE DONNÉES DE TEST POUR LE SYSTÈME DE PESÉE ===")
    print()
    
    # Créer ou récupérer les objets de base
    obj_dict = create_or_get_objects()
    
    print(f"✓ {len(obj_dict['produits'])} produits créés/récupérés")
    print(f"✓ {len(obj_dict['chauffeurs'])} chauffeurs créés/récupérés")
    print(f"✓ {len(obj_dict['clients'])} clients créés/récupérés")
    print(f"✓ {len(obj_dict['fournisseurs'])} fournisseurs créés/récupérés")
    print(f"✓ {len(obj_dict['transporteurs'])} transporteurs créés/récupérés")
    print(f"✓ {len(obj_dict['exportateurs'])} exportateurs créés/récupérés")
    print(f"✓ {len(obj_dict['vehicules'])} véhicules créés/récupérés")
    print(f"✓ {len(obj_dict['remorques'])} remorques créées/récupérées")
    print()
    
    # Générer les pesées
    print("Génération des pesées...")
    pesees_created = 0
    pesees_errors = 0
    
    for i in range(120):  # Générer 120 pesées
        try:
            pesee_data = generate_pesee_data(obj_dict, i)
            
            # Vérifier si la référence existe déjà
            if Pesee.objects.filter(référence=pesee_data['référence']).exists():
                pesee_data['référence'] = generate_reference()
            
            pesee = Pesee.objects.create(**pesee_data)
            pesees_created += 1
            
            if (i + 1) % 20 == 0:
                print(f"  ✓ {i + 1} pesées créées...")
                
        except Exception as e:
            pesees_errors += 1
            print(f"  ✗ Erreur lors de la création de la pesée {i + 1}: {e}")
    
    print()
    print("=== RÉSULTATS ===")
    print(f"✓ {pesees_created} pesées créées avec succès")
    if pesees_errors > 0:
        print(f"✗ {pesees_errors} erreurs rencontrées")
    
    # Statistiques par statut
    print()
    print("=== RÉPARTITION PAR STATUT ===")
    for statut, label in StatutPesee.choices:
        count = Pesee.objects.filter(statut=statut).count()
        print(f"  {label}: {count} pesées")
    
    # Statistiques par type de produit
    print()
    print("=== RÉPARTITION PAR TYPE DE PRODUIT ===")
    for type_prod, label in TypeProduit.choices:
        count = Pesee.objects.filter(produit__type=type_prod).count()
        if count > 0:
            print(f"  {label}: {count} pesées")
    
    print()
    print("=== GÉNÉRATION TERMINÉE ===")
    print("Les données de test sont maintenant disponibles dans la base de données.")
    print("Vous pouvez accéder à la page de statistiques pour voir les graphiques.")

if __name__ == '__main__':
    main()
