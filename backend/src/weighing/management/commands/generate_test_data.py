"""
Commande Django pour générer des données de test pour le système de pesée.
Usage: python manage.py generate_test_data
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from weighing.models import (
    Pesee, Produit, Chauffeur, Client, Fournisseur, Transporteur, 
    Exportateur, Camion, Remorque, StatutPesee, TypeProduit
)
from sitesmgmt.models import Site as SiteModel, Tenant
from datetime import datetime, timedelta
import random
from decimal import Decimal

User = get_user_model()

class Command(BaseCommand):
    help = 'Génère des données de test pour le système de pesée'

    def add_arguments(self, parser):
        parser.add_argument(
            '--count',
            type=int,
            default=120,
            help='Nombre de pesées à générer (défaut: 120)'
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Supprime toutes les pesées existantes avant de générer les nouvelles'
        )

    def handle(self, *args, **options):
        count = options['count']
        clear = options['clear']
        
        self.stdout.write(
            self.style.SUCCESS(f'=== GÉNÉRATION DE {count} PESÉES DE TEST ===')
        )
        
        if clear:
            self.stdout.write('Suppression des pesées existantes...')
            Pesee.objects.all().delete()
            self.stdout.write(
                self.style.WARNING('✓ Toutes les pesées existantes ont été supprimées')
            )
        
        # Créer ou récupérer les objets de base
        obj_dict = self.create_or_get_objects()
        
        # Générer les pesées
        self.generate_pesees(obj_dict, count)
        
        self.stdout.write(
            self.style.SUCCESS('=== GÉNÉRATION TERMINÉE ===')
        )

    def create_or_get_objects(self):
        """Crée ou récupère les objets nécessaires pour les pesées."""
        self.stdout.write('Création/récupération des objets de base...')
        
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
        
        # Récupérer un tenant existant ou créer un site
        tenant = Tenant.objects.first()
        if not tenant:
            tenant = Tenant.objects.create(
                name='Tenant Principal',
                code='TENANT1'
            )
        
        # Récupérer ou créer un site
        site, created = SiteModel.objects.get_or_create(
            name='Site Principal',
            defaults={
                'tenant': tenant,
                'code': 'BAM',
                'address': 'Bamako, Mali',
                'contact_phone': '+22320123456',
                'contact_email': 'contact@site-principal.com'
            }
        )
        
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
            {'nom': 'Ferme Agricole', 'adresse': 'Koutiala, Mali', 'contact': 'Moussa Traoré'},
            {'nom': 'Cotonniers Unis', 'adresse': 'Sikasso, Mali', 'contact': 'Fatoumata Diallo'},
            {'nom': 'Karité Nature', 'adresse': 'Bougouni, Mali', 'contact': 'Ibrahim Keita'},
            {'nom': 'Arachide Bio', 'adresse': 'Ségou, Mali', 'contact': 'Aminata Coulibaly'},
            {'nom': 'Caféiers Mali', 'adresse': 'Kita, Mali', 'contact': 'Boubacar Sangaré'},
            {'nom': 'Cacaoyers Unis', 'adresse': 'Bougouni, Mali', 'contact': 'Mariam Diarra'},
            {'nom': 'Céréaliers Mali', 'adresse': 'Mopti, Mali', 'contact': 'Sékou Konaté'},
            {'nom': 'Agro Producteurs', 'adresse': 'Kayes, Mali', 'contact': 'Aïcha Ouattara'},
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

        # Créer les objets
        produits = self.create_objects(Produit, PRODUITS_DATA, 'produits')
        chauffeurs = self.create_objects(Chauffeur, CHAUFFEURS_DATA, 'chauffeurs')
        clients = self.create_objects(Client, CLIENTS_DATA, 'clients')
        fournisseurs = self.create_objects(Fournisseur, FOURNISSEURS_DATA, 'fournisseurs')
        transporteurs = self.create_objects(Transporteur, TRANSPORTEURS_DATA, 'transporteurs')
        exportateurs = self.create_objects(Exportateur, EXPORTATEURS_DATA, 'exportateurs')
        vehicules = self.create_objects(Camion, VEHICULES_DATA, 'véhicules')
        remorques = self.create_objects(Remorque, REMORQUES_DATA, 'remorques')

        # Créer un pont bascule de test
        from pont_bascule.models import PontBascule
        pont_bascule, created = PontBascule.objects.get_or_create(
            name='Pont Principal',
            defaults={
                'scale_precision': 0.1,
                'status': 'OPERATIONNEL',
                'site': site,
                'tenant': tenant
            }
        )
        if created:
            self.stdout.write(f"  ✓ Pont bascule créé: {pont_bascule.name}")
        else:
            self.stdout.write(f"  ✓ Pont bascule récupéré: {pont_bascule.name}")

        return {
            'user': user,
            'site': site,
            'pont_bascule': pont_bascule,
            'produits': produits,
            'chauffeurs': chauffeurs,
            'clients': clients,
            'fournisseurs': fournisseurs,
            'transporteurs': transporteurs,
            'exportateurs': exportateurs,
            'vehicules': vehicules,
            'remorques': remorques
        }

    def create_objects(self, model_class, data_list, name):
        """Crée les objets pour un modèle donné."""
        objects = []
        for data in data_list:
            if model_class == Produit:
                obj, created = model_class.objects.get_or_create(
                    nom=data['nom'],
                    defaults={
                        'type': data['type'],
                        'categorie': data['categorie'],
                        'poids_moyen': data['poids_moyen'],
                        'unite': 'kg',
                        'qualite_requise': random.choice([True, False]),
                        'prix_unitaire': Decimal(str(random.uniform(500, 2000))),
                        'statut': 'actif'
                    }
                )
            elif model_class == Chauffeur:
                obj, created = model_class.objects.get_or_create(
                    nom=data['nom'],
                    defaults={
                        'prenom': data['prenom'],
                        'telephone': data['telephone'],
                        'permis': data['permis'],
                        'email': f"{data['prenom'].lower()}.{data['nom'].lower().replace(' ', '')}@example.com"
                    }
                )
            elif model_class == Camion:
                obj, created = model_class.objects.get_or_create(
                    immatriculation=data['immatriculation'],
                    defaults={
                        'marque': data['marque'],
                        'modele': data['modele'],
                        'capacite': data['capacite'],
                        'proprietaire': 'PESACORE'
                    }
                )
            elif model_class == Remorque:
                obj, created = model_class.objects.get_or_create(
                    immatriculation=data['immatriculation'],
                    defaults={
                        'marque': data['marque'],
                        'capacite': data['capacite'],
                        'proprietaire': 'PESACORE'
                    }
                )
            elif model_class == Fournisseur:
                obj, created = model_class.objects.get_or_create(
                    nom=data['nom'],
                    defaults={
                        'adresse': data['adresse'],
                        'contact': data['contact'],
                        'email': f"contact@{data['nom'].lower().replace(' ', '')}.com"
                    }
                )
            else:  # Client, Transporteur, Exportateur
                obj, created = model_class.objects.get_or_create(
                    nom=data['nom'],
                    defaults={
                        'adresse': data['adresse'],
                        'telephone': data['telephone'],
                        'email': f"contact@{data['nom'].lower().replace(' ', '')}.com"
                    }
                )
            objects.append(obj)
        
        self.stdout.write(f"  ✓ {len(objects)} {name} créés/récupérés")
        return objects

    def generate_pesees(self, obj_dict, count):
        """Génère les pesées."""
        self.stdout.write(f'Génération de {count} pesées...')
        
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

        pesees_created = 0
        pesees_errors = 0

        for i in range(count):
            try:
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
                
                # Générer référence unique
                reference = self.generate_reference()
                while Pesee.objects.filter(référence=reference).exists():
                    reference = self.generate_reference()
                
                pesee_data = {
                    'référence': reference,
                    'date_heure': pesee_date,
                    'statut': statut,
                    'poids_brut': poids_brut,
                    'poids_tare': poids_tare if statut in [StatutPesee.TARE_ENREGISTREE, StatutPesee.COMPLETEE] else None,
                    'poids_net': poids_net if statut in [StatutPesee.TARE_ENREGISTREE, StatutPesee.COMPLETEE] else None,
                    'heure_entree': heure_entree.time(),
                    'heure_sortie': heure_sortie.time() if statut in [StatutPesee.COMPLETEE, StatutPesee.REFOULEE] else None,
                    'type_pesee': type_pesee,
                    'provenance': random.choice(PROVENANCES),
                    'destination': random.choice(DESTINATIONS),
                    'connaissement': f"CONN{random.randint(100000, 999999)}",
                    'observations': random.choice(OBSERVATIONS),
                    'observations_finales': random.choice(OBSERVATIONS) if statut in [StatutPesee.COMPLETEE, StatutPesee.REFOULEE] else '',
                    'durée_totale': heure_sortie - heure_entree if statut in [StatutPesee.COMPLETEE, StatutPesee.REFOULEE] else None,
                    'agent': obj_dict['user'],
                    'agent_premiere_pesee': obj_dict['user'],
                    'agent_deuxieme_pesee': obj_dict['user'] if statut in [StatutPesee.TARE_ENREGISTREE, StatutPesee.COMPLETEE] else None,
                    'produit': random.choice(obj_dict['produits']),
                    'chauffeur': random.choice(obj_dict['chauffeurs']),
                    'client': random.choice(obj_dict['clients']),
                    'fournisseur': random.choice(obj_dict['fournisseurs']),
                    'transporteur': random.choice(obj_dict['transporteurs']),
                    'exportateur': random.choice(obj_dict['exportateurs']),
                    'camion': random.choice(obj_dict['vehicules']),
                    'remorque': random.choice(obj_dict['remorques']),
                    'pont_bascule': obj_dict['pont_bascule'],
                }
                
                pesee = Pesee.objects.create(**pesee_data)
                pesees_created += 1
                
                if (i + 1) % 20 == 0:
                    self.stdout.write(f"  ✓ {i + 1} pesées créées...")
                    
            except Exception as e:
                pesees_errors += 1
                self.stdout.write(
                    self.style.ERROR(f"  ✗ Erreur lors de la création de la pesée {i + 1}: {e}")
                )
        
        self.stdout.write(f"✓ {pesees_created} pesées créées avec succès")
        if pesees_errors > 0:
            self.stdout.write(
                self.style.WARNING(f"✗ {pesees_errors} erreurs rencontrées")
            )
        
        # Afficher les statistiques
        self.show_statistics()

    def generate_reference(self):
        """Génère une référence unique pour une pesée."""
        year = datetime.now().year
        month = datetime.now().month
        day = datetime.now().day
        random_num = random.randint(1000, 9999)
        return f"P{year}{month:02d}{day:02d}{random_num}"

    def show_statistics(self):
        """Affiche les statistiques des pesées créées."""
        self.stdout.write()
        self.stdout.write(self.style.SUCCESS("=== RÉPARTITION PAR STATUT ==="))
        for statut, label in StatutPesee.choices:
            count = Pesee.objects.filter(statut=statut).count()
            if count > 0:
                self.stdout.write(f"  {label}: {count} pesées")
        
        self.stdout.write()
        self.stdout.write(self.style.SUCCESS("=== RÉPARTITION PAR TYPE DE PRODUIT ==="))
        for type_prod, label in TypeProduit.choices:
            count = Pesee.objects.filter(produit__type=type_prod).count()
            if count > 0:
                self.stdout.write(f"  {label}: {count} pesées")
