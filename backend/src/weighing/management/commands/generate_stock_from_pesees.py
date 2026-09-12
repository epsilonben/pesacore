"""
Commande Django pour générer des mouvements de stock et des stocks 
à partir des pesées complètes existantes.
"""
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.db.models import Q, Sum
from decimal import Decimal
import uuid

from weighing.models import (
    Pesee, Stock, MouvementStock, Magasin, Produit, 
    StatutPesee
)

User = get_user_model()


class Command(BaseCommand):
    help = 'Génère des mouvements de stock et des stocks à partir des pesées complètes'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Simule la génération sans créer de données',
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force la génération même si des stocks existent déjà',
        )
        parser.add_argument(
            '--site-id',
            type=int,
            help='ID du site pour filtrer les pesées',
        )
        parser.add_argument(
            '--magasin-id',
            type=int,
            help='ID du magasin de destination par défaut',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        force = options['force']
        site_id = options.get('site_id')
        magasin_id = options.get('magasin_id')

        self.stdout.write(
            self.style.SUCCESS('🚀 Début de la génération des stocks à partir des pesées...')
        )

        if dry_run:
            self.stdout.write(
                self.style.WARNING('⚠️  Mode simulation activé - aucune donnée ne sera créée')
            )

        try:
            # 1. Récupérer les pesées complètes
            pesees = self.get_pesees_completes(site_id)
            self.stdout.write(f'📊 {pesees.count()} pesées complètes trouvées')

            if pesees.count() == 0:
                self.stdout.write(
                    self.style.WARNING('⚠️  Aucune pesée complète trouvée')
                )
                return

            # 2. Récupérer ou créer le magasin par défaut
            magasin_default = self.get_or_create_default_magasin(magasin_id, site_id)

            # 3. Traiter les pesées par lot
            self.process_pesees(pesees, magasin_default, dry_run, force)

            if not dry_run:
                self.stdout.write(
                    self.style.SUCCESS('✅ Génération des stocks terminée avec succès!')
                )
            else:
                self.stdout.write(
                    self.style.SUCCESS('✅ Simulation terminée - aucune donnée créée')
                )

        except Exception as e:
            raise CommandError(f'Erreur lors de la génération: {str(e)}')

    def get_pesees_completes(self, site_id=None):
        """Récupère les pesées complètes."""
        queryset = Pesee.objects.filter(
            statut=StatutPesee.COMPLETEE,
            poids_net__gt=0,
            produit__isnull=False
        ).select_related('produit', 'magasin', 'fournisseur', 'camion')

        if site_id:
            queryset = queryset.filter(site_id=site_id)

        return queryset

    def get_or_create_default_magasin(self, magasin_id, site_id):
        """Récupère ou crée un magasin par défaut."""
        if magasin_id:
            try:
                return Magasin.objects.get(id=magasin_id)
            except Magasin.DoesNotExist:
                raise CommandError(f'Magasin avec ID {magasin_id} non trouvé')

        # Chercher un magasin par défaut
        magasin = Magasin.objects.filter(
            est_operational=True,
            statut='ACTIF'
        ).first()

        if not magasin and site_id:
            magasin = Magasin.objects.filter(
                site_id=site_id,
                est_operational=True,
                statut='ACTIF'
            ).first()

        if not magasin:
            # Créer un magasin par défaut
            if not site_id:
                raise CommandError('Aucun site spécifié et aucun magasin par défaut trouvé')
            
            magasin = Magasin.objects.create(
                nom='Magasin Principal',
                code='MAG-001',
                type_magasin='MAGASIN',
                adresse='Adresse par défaut',
                ville='Ville par défaut',
                site_id=site_id,
                est_operational=True,
                statut='ACTIF'
            )
            self.stdout.write(f'📦 Magasin par défaut créé: {magasin.nom}')

        return magasin

    def process_pesees(self, pesees, magasin_default, dry_run, force):
        """Traite les pesées pour générer les stocks et mouvements."""
        stats = {
            'stocks_created': 0,
            'stocks_updated': 0,
            'mouvements_created': 0,
            'errors': 0
        }

        # Grouper les pesées par produit et magasin
        pesees_grouped = {}
        
        for pesee in pesees:
            # Déterminer le magasin de destination
            magasin_dest = pesee.magasin if pesee.magasin else magasin_default
            
            key = (pesee.produit.id, magasin_dest.id)
            if key not in pesees_grouped:
                pesees_grouped[key] = []
            pesees_grouped[key].append(pesee)

        self.stdout.write(f'📋 {len(pesees_grouped)} groupes de pesées à traiter')

        for (produit_id, magasin_id), pesees_groupe in pesees_grouped.items():
            try:
                with transaction.atomic():
                    # Récupérer le produit et le magasin
                    produit = Produit.objects.get(id=produit_id)
                    magasin = Magasin.objects.get(id=magasin_id)
                    
                    # Calculer la quantité totale
                    quantite_totale = sum(p.poids_net for p in pesees_groupe)
                    
                    if quantite_totale <= 0:
                        continue

                    # Créer ou mettre à jour le stock
                    stock, created = self.create_or_update_stock(
                        produit, magasin, quantite_totale, dry_run, force
                    )
                    
                    if created:
                        stats['stocks_created'] += 1
                    else:
                        stats['stocks_updated'] += 1

                    # Créer les mouvements de stock
                    for pesee in pesees_groupe:
                        mouvement = self.create_mouvement_stock(
                            pesee, stock, magasin, dry_run
                        )
                        if mouvement:
                            stats['mouvements_created'] += 1

            except Exception as e:
                stats['errors'] += 1
                self.stdout.write(
                    self.style.ERROR(f'❌ Erreur pour le groupe {key}: {str(e)}')
                )

        # Afficher les statistiques
        self.display_stats(stats, dry_run)

    def create_or_update_stock(self, produit, magasin, quantite, dry_run, force):
        """Crée ou met à jour un stock."""
        try:
            stock = Stock.objects.get(produit=produit, magasin=magasin)
            
            if not force and stock.quantite_entree > 0:
                self.stdout.write(
                    f'⚠️  Stock existant pour {produit.nom} dans {magasin.nom} - ignoré'
                )
                return stock, False
            
            if not dry_run:
                stock.quantite_entree += quantite
                stock.save()
            
            self.stdout.write(
                f'📦 Stock mis à jour: {produit.nom} dans {magasin.nom} (+{quantite} kg)'
            )
            return stock, False

        except Stock.DoesNotExist:
            if not dry_run:
                stock = Stock.objects.create(
                    produit=produit,
                    magasin=magasin,
                    quantite_entree=quantite,
                    quantite_sortie=0,
                    stock_actuel=quantite,
                    statut='ACTIF'
                )
            else:
                stock = None
            
            self.stdout.write(
                f'📦 Nouveau stock créé: {produit.nom} dans {magasin.nom} ({quantite} kg)'
            )
            return stock, True

    def create_mouvement_stock(self, pesee, stock, magasin, dry_run):
        """Crée un mouvement de stock."""
        # Générer une référence unique
        reference = f"MV-{pesee.reference}-{uuid.uuid4().hex[:8].upper()}"
        
        if not dry_run:
            mouvement = MouvementStock.objects.create(
                reference=reference,
                produit=pesee.produit,
                pesee=pesee,
                magasin_destination=magasin,
                sens='ENTREE',
                quantite=pesee.poids_net,
                observations=f'Généré automatiquement à partir de la pesée {pesee.reference}',
                numero_lot=pesee.numero_lot or '',
                numero_transfert=pesee.numero_transfert or ''
            )
        else:
            mouvement = None

        self.stdout.write(
            f'🔄 Mouvement créé: {reference} - {pesee.poids_net} kg de {pesee.produit.nom}'
        )
        return mouvement

    def display_stats(self, stats, dry_run):
        """Affiche les statistiques de génération."""
        self.stdout.write('\n' + '='*50)
        self.stdout.write('📊 STATISTIQUES DE GÉNÉRATION')
        self.stdout.write('='*50)
        
        if dry_run:
            self.stdout.write('🔍 Mode simulation - Aucune donnée créée')
        
        self.stdout.write(f'📦 Stocks créés: {stats["stocks_created"]}')
        self.stdout.write(f'📦 Stocks mis à jour: {stats["stocks_updated"]}')
        self.stdout.write(f'🔄 Mouvements créés: {stats["mouvements_created"]}')
        
        if stats['errors'] > 0:
            self.stdout.write(
                self.style.ERROR(f'❌ Erreurs: {stats["errors"]}')
            )
        
        self.stdout.write('='*50)
