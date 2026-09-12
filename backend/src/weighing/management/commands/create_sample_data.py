"""
Commande Django pour créer des données d'exemple pour les modèles de pesée.
Usage: python manage.py create_sample_data
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db import transaction
from weighing.models import (
    Camion, Remorque, Chauffeur, Conditionnement, Client, 
    Exportateur, Transporteur, Fournisseur, Produit
)
from decimal import Decimal


class Command(BaseCommand):
    help = 'Crée des données d\'exemple pour les modèles de pesée'

    def handle(self, *args, **options):
        self.stdout.write('🚀 Création des données d\'exemple...')
        
        try:
            with transaction.atomic():
                # Créer les conditionnements d'abord (utilisés par les produits)
                conditionnements = self.create_conditionnements()
                
                # Créer les fournisseurs
                fournisseurs = self.create_fournisseurs()
                
                # Créer les clients
                clients = self.create_clients()
                
                # Créer les exportateurs
                exportateurs = self.create_exportateurs()
                
                # Créer les transporteurs
                transporteurs = self.create_transporteurs()
                
                # Créer les chauffeurs
                chauffeurs = self.create_chauffeurs()
                
                # Créer les camions
                camions = self.create_camions()
                
                # Créer les remorques avec relations aux camions
                remorques = self.create_remorques(camions)
                
                # Créer les produits avec relations aux conditionnements
                produits = self.create_produits(conditionnements)
                
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✅ Données d\'exemple créées avec succès!\n'
                        f'   - {len(conditionnements)} conditionnements\n'
                        f'   - {len(fournisseurs)} fournisseurs\n'
                        f'   - {len(clients)} clients\n'
                        f'   - {len(exportateurs)} exportateurs\n'
                        f'   - {len(transporteurs)} transporteurs\n'
                        f'   - {len(chauffeurs)} chauffeurs\n'
                        f'   - {len(camions)} camions\n'
                        f'   - {len(remorques)} remorques\n'
                        f'   - {len(produits)} produits'
                    )
                )
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Erreur lors de la création des données: {e}')
            )

    def create_conditionnements(self):
        """Créer des conditionnements d'exemple."""
        conditionnements_data = [
            {
                'nom': 'Sac de 50kg',
                'type': 'sac',
                'capacite': Decimal('50.00'),
                'unite': 'kg',
                'dimensions': '0.8 x 0.4 x 0.6',
                'poids_tare': Decimal('0.15'),
                'statut': 'actif'
            },
            {
                'nom': 'Sac de 25kg',
                'type': 'sac',
                'capacite': Decimal('25.00'),
                'unite': 'kg',
                'dimensions': '0.6 x 0.3 x 0.4',
                'poids_tare': Decimal('0.08'),
                'statut': 'actif'
            },
            {
                'nom': 'Carton de 10kg',
                'type': 'carton',
                'capacite': Decimal('10.00'),
                'unite': 'kg',
                'dimensions': '0.4 x 0.3 x 0.2',
                'poids_tare': Decimal('0.25'),
                'statut': 'actif'
            },
            {
                'nom': 'Bidon de 20L',
                'type': 'bidon',
                'capacite': Decimal('20.00'),
                'unite': 'l',
                'dimensions': '0.3 x 0.3 x 0.4',
                'poids_tare': Decimal('0.80'),
                'statut': 'actif'
            },
            {
                'nom': 'Palette standard',
                'type': 'palette',
                'capacite': Decimal('1000.00'),
                'unite': 'kg',
                'dimensions': '1.2 x 0.8 x 0.15',
                'poids_tare': Decimal('25.00'),
                'statut': 'actif'
            },
            {
                'nom': 'Sac de 100kg',
                'type': 'sac',
                'capacite': Decimal('100.00'),
                'unite': 'kg',
                'dimensions': '1.0 x 0.5 x 0.8',
                'poids_tare': Decimal('0.30'),
                'statut': 'actif'
            }
        ]
        
        conditionnements = []
        for data in conditionnements_data:
            conditionnement, created = Conditionnement.objects.get_or_create(
                nom=data['nom'],
                defaults=data
            )
            if created:
                self.stdout.write(f'   ✅ Conditionnement créé: {conditionnement.nom}')
            conditionnements.append(conditionnement)
        
        return conditionnements

    def create_fournisseurs(self):
        """Créer des fournisseurs d'exemple."""
        fournisseurs_data = [
            {
                'nom': 'Cooperative des Producteurs de Korhogo',
                'adresse': 'Route de Sikasso, Korhogo, Côte d\'Ivoire',
                'contact': 'Moussa Koné',
                'email': 'contact@coop-korhogo.example',
                'coopérative': 'CPA Korhogo',
                'certifications': ['Bio', 'Fair Trade', 'ISO 22000']
            },
            {
                'nom': 'Union des Producteurs de Coton du Nord',
                'adresse': 'Boulevard de la Paix, Odienné, Côte d\'Ivoire',
                'contact': 'Fatou Ouattara',
                'email': 'info@upcn-odienne.ci',
                'coopérative': 'UPCN Odienné',
                'certifications': ['GOTS', 'OCS', 'ISO 9001']
            },
            {
                'nom': 'Coopérative des Producteurs de Karité de Boundiali',
                'adresse': 'Avenue de l\'Indépendance, Boundiali, Côte d\'Ivoire',
                'contact': 'Adama Traoré',
                'email': 'contact@cpk-boundiali.ci',
                'coopérative': 'CPK Boundiali',
                'certifications': ['Bio', 'Organic', 'HACCP']
            },
            {
                'nom': 'Association des Producteurs d\'Arachide de Ferkessédougou',
                'adresse': 'Rue du Marché, Ferkessédougou, Côte d\'Ivoire',
                'contact': 'Kouassi Kouamé',
                'email': 'info@apa-ferke.ci',
                'coopérative': 'APA Ferkessédougou',
                'certifications': ['ISO 22000', 'HACCP']
            },
            {
                'nom': 'Coopérative des Producteurs de Café de Man',
                'adresse': 'Route de Danané, Man, Côte d\'Ivoire',
                'contact': 'Marie Gbato',
                'email': 'contact@cpc-man.ci',
                'coopérative': 'CPC Man',
                'certifications': ['Rainforest Alliance', 'UTZ', 'ISO 9001']
            },
            {
                'nom': 'Union des Producteurs de Cacao de San-Pédro',
                'adresse': 'Boulevard Maritime, San-Pédro, Côte d\'Ivoire',
                'contact': 'Jean-Baptiste Yao',
                'email': 'info@upc-sanpedro.ci',
                'coopérative': 'UPC San-Pédro',
                'certifications': ['Rainforest Alliance', 'Fair Trade', 'ISO 22000']
            }
        ]
        
        fournisseurs = []
        for data in fournisseurs_data:
            fournisseur, created = Fournisseur.objects.get_or_create(
                nom=data['nom'],
                defaults=data
            )
            if created:
                self.stdout.write(f'   ✅ Fournisseur créé: {fournisseur.nom}')
            fournisseurs.append(fournisseur)
        
        return fournisseurs

    def create_clients(self):
        """Créer des clients d'exemple."""
        clients_data = [
            {
                'nom': 'Nestlé Côte d\'Ivoire',
                'type': 'agro-industrie',
                'adresse': 'Zone 4, Abidjan, Côte d\'Ivoire',
                'telephone': '+225 27 22 49 50 00',
                'email': 'contact@nestle.ci',
                'secteur': 'transformation',
                'statut': 'actif'
            },
            {
                'nom': 'Cargill Côte d\'Ivoire',
                'type': 'commerce-international',
                'adresse': 'Plateau, Abidjan, Côte d\'Ivoire',
                'telephone': '+225 27 22 49 51 00',
                'email': 'info@cargill.ci',
                'secteur': 'cereales',
                'statut': 'actif'
            },
            {
                'nom': 'Barry Callebaut Côte d\'Ivoire',
                'type': 'agro-industrie',
                'adresse': 'Zone Industrielle, Abidjan, Côte d\'Ivoire',
                'telephone': '+225 27 22 49 52 00',
                'email': 'contact@barry-callebaut.ci',
                'secteur': 'transformation',
                'statut': 'actif'
            },
            {
                'nom': 'Olam Côte d\'Ivoire',
                'type': 'commerce-international',
                'adresse': 'Cocody, Abidjan, Côte d\'Ivoire',
                'telephone': '+225 27 22 49 53 00',
                'email': 'info@olam.ci',
                'secteur': 'oleagineux',
                'statut': 'actif'
            },
            {
                'nom': 'SIFCA Côte d\'Ivoire',
                'type': 'agro-industrie',
                'adresse': 'Marcory, Abidjan, Côte d\'Ivoire',
                'telephone': '+225 27 22 49 54 00',
                'email': 'contact@sifca.ci',
                'secteur': 'oleagineux',
                'statut': 'actif'
            },
            {
                'nom': 'Sucaf Côte d\'Ivoire',
                'type': 'commerce-international',
                'adresse': 'Riviera, Abidjan, Côte d\'Ivoire',
                'telephone': '+225 27 22 49 55 00',
                'email': 'info@sucaf.ci',
                'secteur': 'cereales',
                'statut': 'actif'
            }
        ]
        
        clients = []
        for data in clients_data:
            client, created = Client.objects.get_or_create(
                nom=data['nom'],
                defaults=data
            )
            if created:
                self.stdout.write(f'   ✅ Client créé: {client.nom}')
            clients.append(client)
        
        return clients

    def create_exportateurs(self):
        """Créer des exportateurs d'exemple."""
        exportateurs_data = [
            {
                'nom': 'Export Côte d\'Ivoire SARL',
                'type': 'entreprise-privee',
                'adresse': 'Zone 4, Abidjan, Côte d\'Ivoire',
                'telephone': '+225 27 22 49 60 00',
                'email': 'contact@export-ci.ci',
                'pays': 'Côte d\'Ivoire',
                'zone': 'ouest-afrique',
                'statut': 'actif'
            },
            {
                'nom': 'Coopérative d\'Exportation du Nord',
                'type': 'cooperative',
                'adresse': 'Korhogo, Côte d\'Ivoire',
                'telephone': '+225 27 22 49 61 00',
                'email': 'info@coop-export-nord.ci',
                'pays': 'Côte d\'Ivoire',
                'zone': 'ouest-afrique',
                'statut': 'actif'
            },
            {
                'nom': 'Négociant International de Cacao',
                'type': 'negociant',
                'adresse': 'Plateau, Abidjan, Côte d\'Ivoire',
                'telephone': '+225 27 22 49 62 00',
                'email': 'contact@negociant-cacao.ci',
                'pays': 'Côte d\'Ivoire',
                'zone': 'ouest-afrique',
                'statut': 'actif'
            },
            {
                'nom': 'Grossiste en Produits Agricoles',
                'type': 'grossiste',
                'adresse': 'Marcory, Abidjan, Côte d\'Ivoire',
                'telephone': '+225 27 22 49 63 00',
                'email': 'info@grossiste-agricole.ci',
                'pays': 'Côte d\'Ivoire',
                'zone': 'ouest-afrique',
                'statut': 'actif'
            },
            {
                'nom': 'Importateur Européen SARL',
                'type': 'importateur',
                'adresse': 'Cocody, Abidjan, Côte d\'Ivoire',
                'telephone': '+225 27 22 49 64 00',
                'email': 'contact@import-europe.ci',
                'pays': 'Côte d\'Ivoire',
                'zone': 'europe',
                'statut': 'actif'
            }
        ]
        
        exportateurs = []
        for data in exportateurs_data:
            exportateur, created = Exportateur.objects.get_or_create(
                nom=data['nom'],
                defaults=data
            )
            if created:
                self.stdout.write(f'   ✅ Exportateur créé: {exportateur.nom}')
            exportateurs.append(exportateur)
        
        return exportateurs

    def create_transporteurs(self):
        """Créer des transporteurs d'exemple."""
        transporteurs_data = [
            {
                'nom': 'Transport Express Côte d\'Ivoire',
                'adresse': 'Zone 4, Abidjan, Côte d\'Ivoire',
                'telephone': '+225 27 22 49 70 00',
                'email': 'contact@transport-express.ci',
                'zone': 'ouest-afrique',
                'statut': 'actif'
            },
            {
                'nom': 'Logistique Nord Côte d\'Ivoire',
                'adresse': 'Korhogo, Côte d\'Ivoire',
                'telephone': '+225 27 22 49 71 00',
                'email': 'info@logistique-nord.ci',
                'zone': 'ouest-afrique',
                'statut': 'actif'
            },
            {
                'nom': 'Transport Maritime Abidjan',
                'adresse': 'Port d\'Abidjan, Côte d\'Ivoire',
                'telephone': '+225 27 22 49 72 00',
                'email': 'contact@transport-maritime.ci',
                'zone': 'international',
                'statut': 'actif'
            },
            {
                'nom': 'Express Routier Côte d\'Ivoire',
                'adresse': 'Marcory, Abidjan, Côte d\'Ivoire',
                'telephone': '+225 27 22 49 73 00',
                'email': 'info@express-routier.ci',
                'zone': 'ouest-afrique',
                'statut': 'actif'
            },
            {
                'nom': 'Transport International SARL',
                'adresse': 'Plateau, Abidjan, Côte d\'Ivoire',
                'telephone': '+225 27 22 49 74 00',
                'email': 'contact@transport-international.ci',
                'zone': 'international',
                'statut': 'actif'
            }
        ]
        
        transporteurs = []
        for data in transporteurs_data:
            transporteur, created = Transporteur.objects.get_or_create(
                nom=data['nom'],
                defaults=data
            )
            if created:
                self.stdout.write(f'   ✅ Transporteur créé: {transporteur.nom}')
            transporteurs.append(transporteur)
        
        return transporteurs

    def create_chauffeurs(self):
        """Créer des chauffeurs d'exemple."""
        chauffeurs_data = [
            {
                'nom': 'Koné',
                'prénom': 'Moussa',
                'permis': 'CI-12345678',
                'téléphone': '+225 07 01 23 45 67',
                'email': 'moussa.kone@email.ci',
                'nombre_livraisons': 45
            },
            {
                'nom': 'Ouattara',
                'prénom': 'Fatou',
                'permis': 'CI-23456789',
                'téléphone': '+225 07 02 34 56 78',
                'email': 'fatou.ouattara@email.ci',
                'nombre_livraisons': 38
            },
            {
                'nom': 'Traoré',
                'prénom': 'Adama',
                'permis': 'CI-34567890',
                'téléphone': '+225 07 03 45 67 89',
                'email': 'adama.traore@email.ci',
                'nombre_livraisons': 52
            },
            {
                'nom': 'Kouamé',
                'prénom': 'Kouassi',
                'permis': 'CI-45678901',
                'téléphone': '+225 07 04 56 78 90',
                'email': 'kouassi.kouame@email.ci',
                'nombre_livraisons': 41
            },
            {
                'nom': 'Gbato',
                'prénom': 'Marie',
                'permis': 'CI-56789012',
                'téléphone': '+225 07 05 67 89 01',
                'email': 'marie.gbato@email.ci',
                'nombre_livraisons': 29
            },
            {
                'nom': 'Yao',
                'prénom': 'Jean-Baptiste',
                'permis': 'CI-67890123',
                'téléphone': '+225 07 06 78 90 12',
                'email': 'jeanbaptiste.yao@email.ci',
                'nombre_livraisons': 63
            }
        ]
        
        chauffeurs = []
        for data in chauffeurs_data:
            chauffeur, created = Chauffeur.objects.get_or_create(
                permis=data['permis'],
                defaults=data
            )
            if created:
                self.stdout.write(f'   ✅ Chauffeur créé: {chauffeur.prénom} {chauffeur.nom}')
            chauffeurs.append(chauffeur)
        
        return chauffeurs

    def create_camions(self):
        """Créer des camions d'exemple."""
        camions_data = [
            {
                'immatriculation': '01AA123CG',
                'marque': 'Mercedes-Benz',
                'modèle': 'Actros 1845',
                'capacité': Decimal('18000.00'),
                'propriétaire': 'Transport Express CI',
                'tare_théorique': Decimal('8500.00'),
                'dernière_pesée': timezone.now() - timezone.timedelta(days=2),
                'nombre_passages': 156,
                'poids_tare_moyen': Decimal('8520.00')
            },
            {
                'immatriculation': '01BB456CG',
                'marque': 'Volvo',
                'modèle': 'FH16 750',
                'capacité': Decimal('20000.00'),
                'propriétaire': 'Logistique Nord CI',
                'tare_théorique': Decimal('9200.00'),
                'dernière_pesée': timezone.now() - timezone.timedelta(days=1),
                'nombre_passages': 203,
                'poids_tare_moyen': Decimal('9180.00')
            },
            {
                'immatriculation': '01CC789CG',
                'marque': 'Scania',
                'modèle': 'R 500',
                'capacité': Decimal('16000.00'),
                'propriétaire': 'Transport Maritime Abidjan',
                'tare_théorique': Decimal('7800.00'),
                'dernière_pesée': timezone.now() - timezone.timedelta(hours=12),
                'nombre_passages': 89,
                'poids_tare_moyen': Decimal('7850.00')
            },
            {
                'immatriculation': '01DD012CG',
                'marque': 'MAN',
                'modèle': 'TGX 26.510',
                'capacité': Decimal('22000.00'),
                'propriétaire': 'Express Routier CI',
                'tare_théorique': Decimal('9800.00'),
                'dernière_pesée': timezone.now() - timezone.timedelta(days=3),
                'nombre_passages': 178,
                'poids_tare_moyen': Decimal('9750.00')
            },
            {
                'immatriculation': '01EE345CG',
                'marque': 'Iveco',
                'modèle': 'Stralis 560',
                'capacité': Decimal('19000.00'),
                'propriétaire': 'Transport International SARL',
                'tare_théorique': Decimal('8900.00'),
                'dernière_pesée': timezone.now() - timezone.timedelta(hours=6),
                'nombre_passages': 134,
                'poids_tare_moyen': Decimal('8920.00')
            },
            {
                'immatriculation': '01FF678CG',
                'marque': 'DAF',
                'modèle': 'XF 510',
                'capacité': Decimal('17000.00'),
                'propriétaire': 'Transport Express CI',
                'tare_théorique': Decimal('8100.00'),
                'dernière_pesée': timezone.now() - timezone.timedelta(days=1),
                'nombre_passages': 95,
                'poids_tare_moyen': Decimal('8080.00')
            }
        ]
        
        camions = []
        for data in camions_data:
            camion, created = Camion.objects.get_or_create(
                immatriculation=data['immatriculation'],
                defaults=data
            )
            if created:
                self.stdout.write(f'   ✅ Camion créé: {camion.immatriculation}')
            camions.append(camion)
        
        return camions

    def create_remorques(self, camions):
        """Créer des remorques d'exemple avec relations aux camions."""
        remorques_data = [
            {
                'immatriculation': '01AA152CG',
                'marque': 'Schmitz',
                'modèle': 'Cargobull S.CS',
                'capacité': Decimal('25000.00'),
                'propriétaire': 'Transport Express CI',
                'longueur': Decimal('13.60'),
                'largeur': Decimal('2.55'),
                'hauteur': Decimal('2.70'),
                'tare_théorique': Decimal('3500.00'),
                'statut': 'actif',
                'notes': 'Remorque frigorifique haute performance'
            },
            {
                'immatriculation': '01BB253CG',
                'marque': 'Krone',
                'modèle': 'Mega Liner',
                'capacité': Decimal('28000.00'),
                'propriétaire': 'Logistique Nord CI',
                'longueur': Decimal('14.60'),
                'largeur': Decimal('2.55'),
                'hauteur': Decimal('2.80'),
                'tare_théorique': Decimal('3800.00'),
                'statut': 'actif',
                'notes': 'Remorque à rideaux avec système de levage'
            },
            {
                'immatriculation': '01CC354CG',
                'marque': 'Kögel',
                'modèle': 'Cool Liner',
                'capacité': Decimal('22000.00'),
                'propriétaire': 'Transport Maritime Abidjan',
                'longueur': Decimal('12.20'),
                'largeur': Decimal('2.50'),
                'hauteur': Decimal('2.60'),
                'tare_théorique': Decimal('3200.00'),
                'statut': 'actif',
                'notes': 'Remorque citerne pour produits liquides'
            },
            {
                'immatriculation': '01DD455CG',
                'marque': 'Lamberet',
                'modèle': 'Refrigerated',
                'capacité': Decimal('24000.00'),
                'propriétaire': 'Express Routier CI',
                'longueur': Decimal('13.20'),
                'largeur': Decimal('2.55'),
                'hauteur': Decimal('2.65'),
                'tare_théorique': Decimal('3400.00'),
                'statut': 'actif',
                'notes': 'Remorque frigorifique avec isolation renforcée'
            },
            {
                'immatriculation': '01EE556CG',
                'marque': 'Chereau',
                'modèle': 'X2',
                'capacité': Decimal('26000.00'),
                'propriétaire': 'Transport International SARL',
                'longueur': Decimal('13.80'),
                'largeur': Decimal('2.55'),
                'hauteur': Decimal('2.75'),
                'tare_théorique': Decimal('3600.00'),
                'statut': 'actif',
                'notes': 'Remorque polyvalente pour tous types de marchandises'
            },
            {
                'immatriculation': '01FF657CG',
                'marque': 'Randon',
                'modèle': 'Truck Box',
                'capacité': Decimal('20000.00'),
                'propriétaire': 'Transport Express CI',
                'longueur': Decimal('11.80'),
                'largeur': Decimal('2.45'),
                'hauteur': Decimal('2.50'),
                'tare_théorique': Decimal('3000.00'),
                'statut': 'actif',
                'notes': 'Remorque bâchée pour transport de vrac'
            }
        ]
        
        remorques = []
        for i, data in enumerate(remorques_data):
            # Associer chaque remorque à un camion (rotation)
            camion_associé = camions[i % len(camions)]
            data['camion_associé'] = camion_associé
            
            remorque, created = Remorque.objects.get_or_create(
                immatriculation=data['immatriculation'],
                defaults=data
            )
            if created:
                self.stdout.write(f'   ✅ Remorque créée: {remorque.immatriculation} (associée à {camion_associé.immatriculation})')
            remorques.append(remorque)
        
        return remorques

    def create_produits(self, conditionnements):
        """Créer des produits d'exemple avec relations aux conditionnements."""
        produits_data = [
            {
                'nom': 'Produit Premium',
                'type': 'ANACARDE',
                'unité': 'kg',
                'qualité_requise': True,
                'prix_unitaire': Decimal('1250.00'),
                'catégorie': 'Oléagineux',
                'description': 'Produit de premiere qualite, calibre et trie',
                'poids_moyen': Decimal('0.85'),
                'statut': 'actif'
            },
            {
                'nom': 'Coton Fibre Longue',
                'type': 'COTON',
                'unité': 'kg',
                'qualité_requise': True,
                'prix_unitaire': Decimal('450.00'),
                'catégorie': 'Fibres',
                'description': 'Coton fibre longue, qualité textile',
                'poids_moyen': Decimal('0.25'),
                'statut': 'actif'
            },
            {
                'nom': 'Karité Amande',
                'type': 'KARITE',
                'unité': 'kg',
                'qualité_requise': True,
                'prix_unitaire': Decimal('800.00'),
                'catégorie': 'Oléagineux',
                'description': 'Amandes de karité séchées et triées',
                'poids_moyen': Decimal('0.15'),
                'statut': 'actif'
            },
            {
                'nom': 'Arachide Décortiquée',
                'type': 'ARACHIDE',
                'unité': 'kg',
                'qualité_requise': True,
                'prix_unitaire': Decimal('650.00'),
                'catégorie': 'Oléagineux',
                'description': 'Arachides décortiquées, qualité alimentaire',
                'poids_moyen': Decimal('0.05'),
                'statut': 'actif'
            },
            {
                'nom': 'Café Robusta',
                'type': 'CAFE',
                'unité': 'kg',
                'qualité_requise': True,
                'prix_unitaire': Decimal('1800.00'),
                'catégorie': 'Stimulants',
                'description': 'Café Robusta, torréfié et moulu',
                'poids_moyen': Decimal('0.50'),
                'statut': 'actif'
            },
            {
                'nom': 'Cacao Fèves',
                'type': 'CACAO',
                'unité': 'kg',
                'qualité_requise': True,
                'prix_unitaire': Decimal('2200.00'),
                'catégorie': 'Stimulants',
                'description': 'Fèves de cacao fermentées et séchées',
                'poids_moyen': Decimal('1.20'),
                'statut': 'actif'
            },
            {
                'nom': 'Blé Tendre',
                'type': 'BLE_TENDRE',
                'unité': 'kg',
                'qualité_requise': False,
                'prix_unitaire': Decimal('180.00'),
                'catégorie': 'Céréales',
                'description': 'Blé tendre de qualité meunière',
                'poids_moyen': Decimal('0.75'),
                'statut': 'actif'
            },
            {
                'nom': 'Maïs Grain',
                'type': 'MAIS',
                'unité': 'kg',
                'qualité_requise': False,
                'prix_unitaire': Decimal('120.00'),
                'catégorie': 'Céréales',
                'description': 'Maïs grain jaune, qualité alimentaire',
                'poids_moyen': Decimal('0.30'),
                'statut': 'actif'
            }
        ]
        
        produits = []
        for i, data in enumerate(produits_data):
            # Associer chaque produit à un conditionnement approprié
            if data['type'] in ['ANACARDE', 'ARACHIDE', 'KARITE']:
                conditionnement = next(c for c in conditionnements if c.type == 'sac' and c.capacite == Decimal('50.00'))
            elif data['type'] in ['COTON', 'CAFE', 'CACAO']:
                conditionnement = next(c for c in conditionnements if c.type == 'sac' and c.capacite == Decimal('25.00'))
            elif data['type'] in ['BLE_TENDRE', 'MAIS']:
                conditionnement = next(c for c in conditionnements if c.type == 'sac' and c.capacite == Decimal('100.00'))
            else:
                conditionnement = conditionnements[0]  # Par défaut
            
            data['conditionnement'] = conditionnement
            
            produit, created = Produit.objects.get_or_create(
                nom=data['nom'],
                defaults=data
            )
            if created:
                self.stdout.write(f'   ✅ Produit créé: {produit.nom} (conditionnement: {conditionnement.nom})')
            produits.append(produit)
        
        return produits
