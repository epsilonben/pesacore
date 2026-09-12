"""
Commande Django pour créer les enregistrements par défaut nécessaires au système de pesée.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from weighing.models import Camion, Chauffeur, Produit, Fournisseur
from sitesmgmt.models import Site
from pont_bascule.models import PontBascule

User = get_user_model()

class Command(BaseCommand):
    help = 'Crée les enregistrements par défaut nécessaires au système de pesée'

    def handle(self, *args, **options):
        """Crée les enregistrements par défaut nécessaires."""
        self.stdout.write("🔧 Création des enregistrements par défaut...")
        self.stdout.write("=" * 60)
        
        # 1. Créer un site par défaut
        site, created = Site.objects.get_or_create(
            name='Site Principal',
            defaults={
                'address': 'Adresse du site principal',
                'contact_phone': '+225 XX XX XX XX',
                'contact_email': 'contact@site.com',
                'is_active': True
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f"✅ Site créé: {site.name}"))
        else:
            self.stdout.write(f"ℹ️  Site existant: {site.name}")
        
        # 2. Créer un pont bascule par défaut
        pont_bascule, created = PontBascule.objects.get_or_create(
            name='Pont Principal',
            defaults={
                'code': 'PB-001',
                'site': site,
                'location': 'Emplacement principal',
                'status': 'ACTIF',
                'network_ip_address': '192.168.1.100',
                'port': 8080,
                'scale_precision': 0.1,
                'scale_unit': 'kg',
                'description': 'Pont bascule principal pour les opérations'
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f"✅ Pont bascule créé: {pont_bascule.name}"))
        else:
            self.stdout.write(f"ℹ️  Pont bascule existant: {pont_bascule.name}")
        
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
            self.stdout.write(self.style.SUCCESS(f"✅ Camion créé: {camion.immatriculation}"))
        else:
            self.stdout.write(f"ℹ️  Camion existant: {camion.immatriculation}")
        
        # 4. Créer un chauffeur par défaut
        chauffeur, created = Chauffeur.objects.get_or_create(
            nom='Chauffeur',
            prenom='Par Défaut',
            defaults={
                'telephone': '+225 XX XX XX XX',
                'email': 'chauffeur@default.com',
                'permis': 'PERM-001',
                'nombre_livraisons': 0
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f"✅ Chauffeur créé: {chauffeur.nom} {chauffeur.prenom}"))
        else:
            self.stdout.write(f"ℹ️  Chauffeur existant: {chauffeur.nom} {chauffeur.prenom}")
        
        # 5. Créer un produit par défaut
        produit, created = Produit.objects.get_or_create(
            nom='Produit Par Défaut',
            defaults={
                'type': 'Produit agricole',
                'unite': 'kg',
                'qualite_requise': True,
                'prix_unitaire': 1000.0,
                'categorie': 'Produits agricoles',
                'description': 'Produit par défaut pour les tests',
                'statut': 'ACTIF'
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f"✅ Produit créé: {produit.nom}"))
        else:
            self.stdout.write(f"ℹ️  Produit existant: {produit.nom}")
        
        # 6. Créer un fournisseur par défaut
        fournisseur, created = Fournisseur.objects.get_or_create(
            nom='Fournisseur Par Défaut',
            defaults={
                'adresse': 'Adresse du fournisseur',
                'contact': 'Contact Principal',
                'email': 'fournisseur@default.com',
                'cooperative': 'Coopérative par défaut',
                'certifications': 'Certifications par défaut'
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f"✅ Fournisseur créé: {fournisseur.nom}"))
        else:
            self.stdout.write(f"ℹ️  Fournisseur existant: {fournisseur.nom}")
        
        self.stdout.write(self.style.SUCCESS("\n🎉 Enregistrements par défaut créés avec succès!"))
        self.stdout.write(f"📋 Résumé:")
        self.stdout.write(f"   - Site: {site.name} (ID: {site.id})")
        self.stdout.write(f"   - Pont bascule: {pont_bascule.name} (ID: {pont_bascule.id})")
        self.stdout.write(f"   - Camion: {camion.immatriculation} (ID: {camion.id})")
        self.stdout.write(f"   - Chauffeur: {chauffeur.nom} {chauffeur.prenom} (ID: {chauffeur.id})")
        self.stdout.write(f"   - Produit: {produit.nom} (ID: {produit.id})")
        self.stdout.write(f"   - Fournisseur: {fournisseur.nom} (ID: {fournisseur.id})")
