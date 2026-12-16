"""
Vues API pour la gestion des stocks.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from core.tenant_context import scope_mouvement_queryset, scope_queryset, user_can_access_site
from core.openapi import swagger_fake_queryset, StockReportSerializer
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view

from django.db import transaction
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from django.db.models import Q, Sum, Count, Avg, F
from datetime import datetime, timedelta
from decimal import Decimal
from collections import defaultdict

from .models import Stock, MouvementStock, Pesee, Magasin, StatutPesee
from .stock_serializers import (
    StockSerializer, StockListSerializer, MouvementStockSerializer, 
    MouvementStockListSerializer, MiseEnStockSerializer, PeseeCompleteSerializer
)
from .stock_generation_views import StockGenerationMixin
from core.utils.responses import success_response, error_response
import logging

logger = logging.getLogger(__name__)
User = get_user_model()


class StockViewSet(StockGenerationMixin, viewsets.ModelViewSet):
    """ViewSet pour la gestion des stocks."""
    
    queryset = Stock.objects.all()
    serializer_class = StockSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['produit', 'magasin', 'statut']
    search_fields = ['produit__nom', 'magasin__nom']
    ordering_fields = ['stock_actuel', 'date_mise_a_jour', 'created_at']
    ordering = ['-date_mise_a_jour']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return StockListSerializer
        return StockSerializer
    
    def get_queryset(self):
        """Filtrer les stocks selon les permissions utilisateur."""
        queryset = super().get_queryset()
        fake = swagger_fake_queryset(self, queryset)
        if fake is not None:
            return fake
        queryset = scope_queryset(queryset, self.request, tenant_field=None, site_field='magasin__site')

        site_id = self.request.query_params.get('site_id')
        if site_id:
            from sitesmgmt.models import Site
            site = Site.objects.filter(id=site_id).first()
            if site is None or not user_can_access_site(self.request.user, site):
                return queryset.none()
            queryset = queryset.filter(magasin__site_id=site_id)
        
        return queryset
    
    @action(detail=False, methods=['get'], url_path='niveaux-stock')
    def niveaux_stock(self, request):
        """Obtenir les stocks par niveau (critique, faible, normal, plein)."""
        niveau = request.query_params.get('niveau', 'NORMAL')
        
        stocks = self.get_queryset()
        stocks_niveau = []
        
        for stock in stocks:
            if stock.niveau_stock == niveau:
                stocks_niveau.append(stock)
        
        serializer = self.get_serializer(stocks_niveau, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], url_path='alertes')
    def alertes(self, request):
        """Obtenir les stocks nécessitant une attention (critique, faible)."""
        stocks = self.get_queryset()
        stocks_alerte = []
        
        for stock in stocks:
            if stock.niveau_stock in ['CRITIQUE', 'FAIBLE']:
                stocks_alerte.append(stock)
        
        serializer = self.get_serializer(stocks_alerte, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], url_path='rapport-mensuel')
    def rapport_mensuel(self, request):
        """Génère un rapport mensuel des stocks."""
        try:
            annee = request.query_params.get('annee', timezone.now().year)
            mois = request.query_params.get('mois')
            site_id = request.query_params.get('site_id')
            
            # Validation des paramètres
            try:
                annee = int(annee)
            except (ValueError, TypeError):
                return error_response("Année invalide")
            
            if mois:
                try:
                    mois = int(mois)
                    if mois < 1 or mois > 12:
                        return error_response("Mois invalide (1-12)")
                except (ValueError, TypeError):
                    return error_response("Mois invalide")
            
            # Construire la requête
            queryset = self.get_queryset()
            
            # Filtrer par site si spécifié
            if site_id:
                queryset = queryset.filter(magasin__site_id=site_id)
            
            # Filtrer par période
            date_debut = datetime(annee, mois or 1, 1)
            if mois:
                if mois == 12:
                    date_fin = datetime(annee + 1, 1, 1) - timedelta(days=1)
                else:
                    date_fin = datetime(annee, mois + 1, 1) - timedelta(days=1)
            else:
                date_fin = datetime(annee + 1, 1, 1) - timedelta(days=1)
            
            # Récupérer les mouvements de la période
            mouvements = scope_mouvement_queryset(MouvementStock.objects.all(), request).filter(
                date_mouvement__date__range=[date_debut.date(), date_fin.date()]
            )
            
            if site_id:
                mouvements = mouvements.filter(
                    Q(magasin_source__site_id=site_id) | 
                    Q(magasin_destination__site_id=site_id)
                )
            
            # Calculer les statistiques
            mouvements_entree = mouvements.filter(sens='ENTREE')
            mouvements_sortie = mouvements.filter(sens='SORTIE')
            
            total_entrees = mouvements_entree.aggregate(
                total=Sum('quantite')
            )['total'] or Decimal('0')
            
            total_sorties = mouvements_sortie.aggregate(
                total=Sum('quantite')
            )['total'] or Decimal('0')
            
            # Stocks par produit
            stocks_par_produit = []
            for stock in queryset:
                mouvements_produit = mouvements.filter(produit=stock.produit)
                entree_produit = mouvements_produit.filter(sens='ENTREE').aggregate(
                    total=Sum('quantite')
                )['total'] or Decimal('0')
                
                sortie_produit = mouvements_produit.filter(sens='SORTIE').aggregate(
                    total=Sum('quantite')
                )['total'] or Decimal('0')
                
                stocks_par_produit.append({
                    'produit_id': stock.produit.id,
                    'produit_nom': stock.produit.nom,
                    'magasin_nom': stock.magasin.nom,
                    'stock_initial': float(stock.stock_actuel - entree_produit + sortie_produit),
                    'entrees': float(entree_produit),
                    'sorties': float(sortie_produit),
                    'stock_final': float(stock.stock_actuel),
                    'variation': float(entree_produit - sortie_produit)
                })
            
            # Statistiques générales
            stats = {
                'periode': {
                    'annee': annee,
                    'mois': mois,
                    'date_debut': date_debut.strftime('%Y-%m-%d'),
                    'date_fin': date_fin.strftime('%Y-%m-%d')
                },
                'totaux': {
                    'entrees': float(total_entrees),
                    'sorties': float(total_sorties),
                    'variation_nette': float(total_entrees - total_sorties)
                },
                'nombre_mouvements': mouvements.count(),
                'nombre_produits': len(stocks_par_produit),
                'stocks_par_produit': stocks_par_produit
            }
            
            return success_response(stats)
            
        except Exception as e:
            logger.error(f"Erreur dans rapport_mensuel: {str(e)}")
            return error_response(f"Erreur lors de la génération du rapport: {str(e)}")


class MouvementStockViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des mouvements de stock."""
    
    queryset = MouvementStock.objects.all()
    serializer_class = MouvementStockSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['produit', 'sens', 'type_sortie', 'magasin_source', 'magasin_destination']
    search_fields = ['produit__nom', 'pesee__reference', 'reference']
    ordering_fields = ['date_mouvement', 'quantite']
    ordering = ['-date_mouvement']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return MouvementStockListSerializer
        return MouvementStockSerializer
    
    def get_queryset(self):
        """Filtrer les mouvements selon les permissions utilisateur."""
        queryset = super().get_queryset()
        fake = swagger_fake_queryset(self, queryset)
        if fake is not None:
            return fake
        queryset = scope_mouvement_queryset(queryset, self.request)
        
        # Optimiser les requêtes avec select_related pour éviter les requêtes N+1
        queryset = queryset.select_related(
            'produit',
            'pesee', 
            'pesee__camion',
            'pesee__chauffeur',
            'pesee__fournisseur',
            'pesee__client',
            'pesee__exportateur',
            'magasin_source',
            'magasin_destination',
            'operateur'
        )
        
        # Filtrer par site si nécessaire
        site_id = self.request.query_params.get('site_id')
        if site_id:
            queryset = queryset.filter(
                Q(magasin_source__site_id=site_id) | 
                Q(magasin_destination__site_id=site_id)
            )
        
        return queryset
    
    @action(detail=False, methods=['get'], url_path='par-produit')
    def par_produit(self, request):
        """Obtenir les mouvements groupés par produit."""
        produit_id = request.query_params.get('produit_id')
        if not produit_id:
            return error_response("ID du produit requis")
        
        mouvements = self.get_queryset().filter(produit_id=produit_id)
        serializer = self.get_serializer(mouvements, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], url_path='par-magasin')
    def par_magasin(self, request):
        """Obtenir les mouvements par magasin."""
        magasin_id = request.query_params.get('magasin_id')
        if not magasin_id:
            return error_response("ID du magasin requis")
        
        mouvements = self.get_queryset().filter(
            Q(magasin_source_id=magasin_id) | 
            Q(magasin_destination_id=magasin_id)
        )
        serializer = self.get_serializer(mouvements, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], url_path='quotidiens')
    def mouvements_quotidiens(self, request):
        """Génère un rapport des mouvements quotidiens."""
        try:
            date_debut = request.query_params.get('date_debut')
            date_fin = request.query_params.get('date_fin')
            site_id = request.query_params.get('site_id')
            
            # Validation des paramètres de date
            if not date_debut or not date_fin:
                return error_response("Les paramètres date_debut et date_fin sont requis")
            
            try:
                date_debut = datetime.strptime(date_debut, '%Y-%m-%d').date()
                date_fin = datetime.strptime(date_fin, '%Y-%m-%d').date()
            except ValueError:
                return error_response("Format de date invalide. Utilisez YYYY-MM-DD")
            
            if date_debut > date_fin:
                return error_response("La date de début doit être antérieure à la date de fin")
            
            # Récupérer les mouvements de la période
            mouvements = self.get_queryset().filter(
                date_mouvement__date__range=[date_debut, date_fin]
            )
            
            # Grouper par jour
            mouvements_par_jour = {}
            for mouvement in mouvements:
                date_mouvement = mouvement.date_mouvement.date()
                if date_mouvement not in mouvements_par_jour:
                    mouvements_par_jour[date_mouvement] = {
                        'date': date_mouvement.strftime('%Y-%m-%d'),
                        'entrees': [],
                        'sorties': [],
                        'total_entrees': 0,
                        'total_sorties': 0,
                        'net_change': 0
                    }
                
                mouvement_data = {
                    'id': mouvement.id,
                    'reference': mouvement.reference,
                    'produit_nom': mouvement.produit.nom,
                    'quantite': float(mouvement.quantite),
                    'magasin_source': mouvement.magasin_source.nom if mouvement.magasin_source else None,
                    'magasin_destination': mouvement.magasin_destination.nom if mouvement.magasin_destination else None,
                    'heure': mouvement.date_mouvement.time().strftime('%H:%M'),
                    'operateur': mouvement.operateur.get_full_name() if mouvement.operateur else None
                }
                
                if mouvement.sens == 'ENTREE':
                    mouvements_par_jour[date_mouvement]['entrees'].append(mouvement_data)
                    mouvements_par_jour[date_mouvement]['total_entrees'] += float(mouvement.quantite)
                else:
                    mouvements_par_jour[date_mouvement]['sorties'].append(mouvement_data)
                    mouvements_par_jour[date_mouvement]['total_sorties'] += float(mouvement.quantite)
            
            # Calculer le changement net pour chaque jour
            for date_mouvement in mouvements_par_jour:
                mouvements_par_jour[date_mouvement]['net_change'] = (
                    mouvements_par_jour[date_mouvement]['total_entrees'] - 
                    mouvements_par_jour[date_mouvement]['total_sorties']
                )
            
            # Convertir en liste triée par date
            resultat = sorted(mouvements_par_jour.values(), key=lambda x: x['date'])
            
            # Statistiques globales
            total_entrees = sum(day['total_entrees'] for day in resultat)
            total_sorties = sum(day['total_sorties'] for day in resultat)
            
            return success_response({
                'periode': {
                    'date_debut': date_debut.strftime('%Y-%m-%d'),
                    'date_fin': date_fin.strftime('%Y-%m-%d'),
                    'nombre_jours': len(resultat)
                },
                'totaux': {
                    'entrees': total_entrees,
                    'sorties': total_sorties,
                    'variation_nette': total_entrees - total_sorties
                },
                'mouvements_quotidiens': resultat
            })
            
        except Exception as e:
            logger.error(f"Erreur dans mouvements_quotidiens: {str(e)}")
            return error_response(f"Erreur lors de la génération du rapport: {str(e)}")
    
    @action(detail=False, methods=['get'], url_path='detaille')
    def enregistrements_detailles(self, request):
        """Génère un rapport détaillé des mouvements de stock."""
        try:
            date_debut = request.query_params.get('date_debut')
            date_fin = request.query_params.get('date_fin')
            site_id = request.query_params.get('site_id')
            produit_id = request.query_params.get('produit_id')
            magasin_id = request.query_params.get('magasin_id')
            
            # Validation des paramètres de date
            if not date_debut or not date_fin:
                return error_response("Les paramètres date_debut et date_fin sont requis")
            
            try:
                date_debut = datetime.strptime(date_debut, '%Y-%m-%d').date()
                date_fin = datetime.strptime(date_fin, '%Y-%m-%d').date()
            except ValueError:
                return error_response("Format de date invalide. Utilisez YYYY-MM-DD")
            
            if date_debut > date_fin:
                return error_response("La date de début doit être antérieure à la date de fin")
            
            # Récupérer les mouvements de la période
            mouvements = self.get_queryset().filter(
                date_mouvement__date__range=[date_debut, date_fin]
            )
            
            # Appliquer les filtres supplémentaires
            if produit_id:
                mouvements = mouvements.filter(produit_id=produit_id)
            
            if magasin_id:
                mouvements = mouvements.filter(
                    Q(magasin_source_id=magasin_id) | 
                    Q(magasin_destination_id=magasin_id)
                )
            
            # Construire les enregistrements détaillés
            enregistrements = []
            for mouvement in mouvements:
                enregistrement = {
                    'id': mouvement.id,
                    'reference': mouvement.reference,
                    'date_mouvement': mouvement.date_mouvement.strftime('%Y-%m-%d %H:%M'),
                    'produit': {
                        'id': mouvement.produit.id,
                        'nom': mouvement.produit.nom,
                        'code': getattr(mouvement.produit, 'code', ''),
                        'type': getattr(mouvement.produit, 'type', '')
                    },
                    'sens': mouvement.sens,
                    'sens_display': mouvement.get_sens_display(),
                    'quantite': float(mouvement.quantite),
                    'magasin_source': {
                        'id': mouvement.magasin_source.id,
                        'nom': mouvement.magasin_source.nom,
                        'code': mouvement.magasin_source.code
                    } if mouvement.magasin_source else None,
                    'magasin_destination': {
                        'id': mouvement.magasin_destination.id,
                        'nom': mouvement.magasin_destination.nom,
                        'code': mouvement.magasin_destination.code
                    } if mouvement.magasin_destination else None,
                    'pesee': {
                        'id': mouvement.pesee.id,
                        'reference': mouvement.pesee.reference,
                        'date_heure': mouvement.pesee.date_heure.strftime('%Y-%m-%d %H:%M'),
                        'poids_net': float(mouvement.pesee.poids_net) if mouvement.pesee.poids_net else 0
                    } if mouvement.pesee else None,
                    'operateur': {
                        'id': mouvement.operateur.id,
                        'nom': mouvement.operateur.get_full_name(),
                        'username': mouvement.operateur.username
                    } if mouvement.operateur else None,
                    'type_sortie': mouvement.type_sortie,
                    'type_sortie_display': mouvement.get_type_sortie_display() if mouvement.type_sortie else None,
                    'observations': mouvement.observations,
                    'numero_lot': mouvement.numero_lot,
                    'numero_transfert': mouvement.numero_transfert,
                    'created_at': mouvement.created_at.strftime('%Y-%m-%d %H:%M:%S')
                }
                enregistrements.append(enregistrement)
            
            # Trier par date de mouvement (plus récent en premier)
            enregistrements.sort(key=lambda x: x['date_mouvement'], reverse=True)
            
            # Statistiques
            total_entrees = sum(
                e['quantite'] for e in enregistrements if e['sens'] == 'ENTREE'
            )
            total_sorties = sum(
                e['quantite'] for e in enregistrements if e['sens'] == 'SORTIE'
            )
            
            # Grouper par produit pour les statistiques
            produits_stats = {}
            for enregistrement in enregistrements:
                produit_id = enregistrement['produit']['id']
                if produit_id not in produits_stats:
                    produits_stats[produit_id] = {
                        'produit': enregistrement['produit'],
                        'entrees': 0,
                        'sorties': 0,
                        'nombre_mouvements': 0
                    }
                
                if enregistrement['sens'] == 'ENTREE':
                    produits_stats[produit_id]['entrees'] += enregistrement['quantite']
                else:
                    produits_stats[produit_id]['sorties'] += enregistrement['quantite']
                
                produits_stats[produit_id]['nombre_mouvements'] += 1
            
            return success_response({
                'periode': {
                    'date_debut': date_debut.strftime('%Y-%m-%d'),
                    'date_fin': date_fin.strftime('%Y-%m-%d'),
                    'nombre_mouvements': len(enregistrements)
                },
                'totaux': {
                    'entrees': total_entrees,
                    'sorties': total_sorties,
                    'variation_nette': total_entrees - total_sorties
                },
                'statistiques_par_produit': list(produits_stats.values()),
                'enregistrements': enregistrements
            })
            
        except Exception as e:
            logger.error(f"Erreur dans enregistrements_detailles: {str(e)}")
            return error_response(f"Erreur lors de la génération du rapport: {str(e)}")


class PeseeCompleteViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet pour les pesées complètes (pour la mise en stock)."""
    
    queryset = Pesee.objects.filter(statut=StatutPesee.COMPLETEE, en_stock=False)
    serializer_class = PeseeCompleteSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['type_pesee', 'produit', 'fournisseur', 'magasin']
    search_fields = ['reference', 'produit__nom', 'fournisseur__nom', 'camion__immatriculation']
    ordering_fields = ['date_heure', 'poids_net']
    ordering = ['-date_heure']
    
    def get_queryset(self):
        """Filtrer les pesées complètes non mises en stock."""
        queryset = super().get_queryset()
        fake = swagger_fake_queryset(self, queryset)
        if fake is not None:
            return fake
        queryset = scope_queryset(queryset, self.request)

        site_id = self.request.query_params.get('site_id')
        if site_id:
            from sitesmgmt.models import Site
            site = Site.objects.filter(id=site_id).first()
            if site is None or not user_can_access_site(self.request.user, site):
                return queryset.none()
            queryset = queryset.filter(magasin__site_id=site_id)
        
        return queryset
    
    @action(detail=False, methods=['post'], url_path='mettre-en-stock')
    def mettre_en_stock(self, request):
        """Mettre en stock les pesées sélectionnées."""
        serializer = MiseEnStockSerializer(data=request.data)
        
        if not serializer.is_valid():
            return error_response("Données invalides", serializer.errors)
        
        data = serializer.validated_data
        pesees_ids = data['pesees']
        magasin_destination_id = data.get('magasin_destination')
        magasin_source_id = data.get('magasin_source')
        type_sortie = data.get('type_sortie')
        observations = data.get('observations', '')
        
        try:
            with transaction.atomic():
                # Récupérer les pesées
                pesees = scope_queryset(Pesee.objects.filter(id__in=pesees_ids), request)
                
                # Créer les mouvements de stock
                mouvements_crees = []
                
                for pesee in pesees:
                    # Créer le(s) mouvement(s) selon le type de pesée
                    if pesee.type_pesee == 'reception':
                        # Un seul mouvement d'entrée
                        mouvement = MouvementStock.objects.create(
                            produit=pesee.produit,
                            pesee=pesee,
                            lot=pesee.lot,
                            magasin_destination_id=magasin_destination_id,
                            sens='ENTREE',
                            quantite=pesee.poids_net,
                            operateur=request.user,
                            observations=observations,
                            numero_lot=pesee.numero_lot or (pesee.lot.code if pesee.lot_id else ''),
                            type_mouvement='PESEE',
                        )
                        mouvement.mettre_a_jour_stock()
                        mouvements_crees.append(mouvement)
                        if pesee.lot_id and magasin_destination_id:
                            from weighing.services.stock_lot_service import get_or_create_stock_lot
                            from decimal import Decimal
                            sl = get_or_create_stock_lot(pesee.lot, mouvement.magasin_destination)
                            sl.quantite_disponible_kg = (
                                sl.quantite_disponible_kg or Decimal('0')
                            ) + Decimal(str(pesee.poids_net or 0))
                            sl.save(update_fields=['quantite_disponible_kg', 'updated_at'])
                        
                    elif pesee.type_pesee == 'expedition':
                        # Un seul mouvement de sortie
                        mouvement = MouvementStock.objects.create(
                            produit=pesee.produit,
                            pesee=pesee,
                            lot=pesee.lot,
                            magasin_source_id=magasin_source_id,
                            sens='SORTIE',
                            type_sortie=type_sortie,
                            quantite=pesee.poids_net,
                            operateur=request.user,
                            observations=observations,
                            numero_lot=pesee.numero_lot or (pesee.lot.code if pesee.lot_id else ''),
                            type_mouvement='PESEE',
                        )
                        mouvement.mettre_a_jour_stock()
                        mouvements_crees.append(mouvement)
                        
                    elif pesee.type_pesee == 'transfert':
                        # Deux mouvements : sortie et entrée
                        # Mouvement de sortie
                        mouvement_sortie = MouvementStock.objects.create(
                            produit=pesee.produit,
                            pesee=pesee,
                            lot=pesee.lot,
                            magasin_source_id=magasin_source_id,
                            sens='SORTIE',
                            quantite=pesee.poids_net,
                            operateur=request.user,
                            observations=observations,
                            numero_lot=pesee.numero_lot or (pesee.lot.code if pesee.lot_id else ''),
                            numero_transfert=pesee.numero_transfert,
                            type_mouvement='PESEE',
                        )
                        mouvement_sortie.mettre_a_jour_stock()
                        mouvements_crees.append(mouvement_sortie)
                        
                        # Mouvement d'entrée
                        mouvement_entree = MouvementStock.objects.create(
                            produit=pesee.produit,
                            pesee=pesee,
                            lot=pesee.lot,
                            magasin_destination_id=magasin_destination_id,
                            sens='ENTREE',
                            quantite=pesee.poids_net,
                            operateur=request.user,
                            observations=observations,
                            numero_lot=pesee.numero_lot or (pesee.lot.code if pesee.lot_id else ''),
                            numero_transfert=pesee.numero_transfert,
                            type_mouvement='PESEE',
                        )
                        mouvement_entree.mettre_a_jour_stock()
                        mouvements_crees.append(mouvement_entree)
                    
                    # Marquer la pesée comme mise en stock
                    pesee.en_stock = True
                    pesee.date_mise_en_stock = timezone.now()
                    pesee.note_mise_en_stock = observations
                    pesee.gestionnaire_stock = request.user
                    pesee.save()
                
                # Retourner les mouvements créés
                serializer_mouvements = MouvementStockSerializer(mouvements_crees, many=True)
                
                return success_response(
                    f"{len(pesees)} pesée(s) mise(s) en stock avec succès",
                    {
                        'mouvements': serializer_mouvements.data,
                        'pesees_traitees': len(pesees)
                    }
                )
                
        except Exception as e:
            logger.error(f"Erreur lors de la mise en stock: {str(e)}")
            return error_response(f"Erreur lors de la mise en stock: {str(e)}")
    
    @action(detail=False, methods=['get'], url_path='statistiques')
    def statistiques(self, request):
        """Obtenir les statistiques des pesées complètes."""
        queryset = self.get_queryset()
        
        stats = {
            'total_pesees': queryset.count(),
            'par_type': {},
            'par_produit': {},
            'poids_total': 0
        }
        
        # Statistiques par type
        for type_pesee in ['reception', 'expedition', 'transfert']:
            count = queryset.filter(type_pesee=type_pesee).count()
            stats['par_type'][type_pesee] = count
        
        # Statistiques par produit
        produits = queryset.values('produit__nom').distinct()
        for produit in produits:
            nom_produit = produit['produit__nom']
            count = queryset.filter(produit__nom=nom_produit).count()
            stats['par_produit'][nom_produit] = count
        
        # Poids total
        stats['poids_total'] = sum(p.poids_net or 0 for p in queryset)
        
        return Response(stats)


@extend_schema_view(
    mouvements_quotidiens=extend_schema(
        parameters=[
            OpenApiParameter('date_debut', str, OpenApiParameter.QUERY, required=True),
            OpenApiParameter('date_fin', str, OpenApiParameter.QUERY, required=True),
        ],
        responses=StockReportSerializer,
    ),
    rapport_mensuel=extend_schema(responses=StockReportSerializer),
    enregistrements_detailles=extend_schema(responses=StockReportSerializer),
)
class StockReportsViewSet(viewsets.ViewSet):
    """ViewSet pour les rapports de stock avec toutes les relations."""
    
    permission_classes = [IsAuthenticated]
    serializer_class = StockReportSerializer
    
    @action(detail=False, methods=['get'], url_path='mouvements-quotidiens')
    def mouvements_quotidiens(self, request):
        """Rapport des mouvements quotidiens avec toutes les relations."""
        try:
            date_debut = request.query_params.get('date_debut')
            date_fin = request.query_params.get('date_fin')
            
            if not date_debut or not date_fin:
                return error_response("Les paramètres date_debut et date_fin sont requis")
            
            # Convertir les dates
            date_debut = datetime.strptime(date_debut, '%Y-%m-%d').date()
            date_fin = datetime.strptime(date_fin, '%Y-%m-%d').date()
            
            # Récupérer les mouvements avec toutes les relations (exclure les quantités nulles)
            mouvements = scope_mouvement_queryset(MouvementStock.objects.all(), request).filter(
                date_mouvement__date__range=[date_debut, date_fin]
            ).exclude(
                quantite=0  # Exclure les mouvements avec quantité = 0 (inclure positifs et négatifs)
            ).select_related(
                'produit', 'pesee', 'pesee__camion', 'pesee__chauffeur', 
                'pesee__fournisseur', 'pesee__client', 'pesee__exportateur',
                'magasin_source', 'magasin_destination', 'operateur'
            ).order_by('date_mouvement')
            
            # Grouper par date
            mouvements_par_date = defaultdict(lambda: {
                'date': '',
                'entrees': [],
                'sorties': [],
                'total_entrees': 0,
                'total_sorties': 0,
                'net_change': 0,
                'stock_initial': 0,
                'stock_final': 0
            })
            
            logger.info(f"Nombre de mouvements à traiter: {len(mouvements)}")
            for mouvement in mouvements:
                date_str = mouvement.date_mouvement.strftime('%Y-%m-%d')
                logger.info(f"Traitement mouvement {mouvement.id}: {date_str}, quantité: {mouvement.quantite}, sens: {mouvement.sens}")
                mouvements_par_date[date_str]['date'] = date_str
                
                mouvement_data = {
                    'produit': mouvement.produit.nom if mouvement.produit else 'Produit inconnu',
                    'quantite': float(mouvement.quantite),
                    'reference': mouvement.reference,
                    'operateur': mouvement.operateur.get_full_name() or mouvement.operateur.username if mouvement.operateur else 'Utilisateur inconnu',
                    'magasin': mouvement.magasin_destination.nom if mouvement.magasin_destination else 'Magasin inconnu',
                    # Informations de la pesée
                    'pesee_reference': mouvement.pesee.reference if mouvement.pesee else '',
                    'date_pesee': mouvement.pesee.date_heure.strftime('%Y-%m-%d %H:%M') if mouvement.pesee and mouvement.pesee.date_heure else '',
                    'poids_net': float(mouvement.pesee.poids_net) if mouvement.pesee and mouvement.pesee.poids_net else 0,
                    'nombre_sacs': mouvement.pesee.nb_sacs_acceptes if mouvement.pesee else 0,
                    # Informations du véhicule
                    'camion': {
                        'immatriculation': mouvement.pesee.camion.immatriculation if mouvement.pesee and mouvement.pesee.camion else '',
                        'marque': mouvement.pesee.camion.marque if mouvement.pesee and mouvement.pesee.camion else '',
                        'modele': mouvement.pesee.camion.modele if mouvement.pesee and mouvement.pesee.camion else ''
                    },
                    # Informations du chauffeur
                    'chauffeur': {
                        'nom': mouvement.pesee.chauffeur.nom if mouvement.pesee and mouvement.pesee.chauffeur else '',
                        'prenom': mouvement.pesee.chauffeur.prenom if mouvement.pesee and mouvement.pesee.chauffeur else '',
                        'telephone': mouvement.pesee.chauffeur.telephone if mouvement.pesee and mouvement.pesee.chauffeur else ''
                    },
                    # Informations du fournisseur
                    'fournisseur': {
                        'nom': mouvement.pesee.fournisseur.nom if mouvement.pesee and mouvement.pesee.fournisseur else '',
                        'adresse': mouvement.pesee.fournisseur.adresse if mouvement.pesee and mouvement.pesee.fournisseur else '',
                        'telephone': mouvement.pesee.fournisseur.contact if mouvement.pesee and mouvement.pesee.fournisseur else ''
                    },
                    # Informations du client
                    'client': {
                        'nom': mouvement.pesee.client.nom if mouvement.pesee and mouvement.pesee.client else '',
                        'adresse': mouvement.pesee.client.adresse if mouvement.pesee and mouvement.pesee.client else '',
                        'telephone': mouvement.pesee.client.telephone if mouvement.pesee and mouvement.pesee.client else ''
                    },
                    # Informations de l'exportateur
                    'exportateur': {
                        'nom': mouvement.pesee.exportateur.nom if mouvement.pesee and mouvement.pesee.exportateur else '',
                        'adresse': mouvement.pesee.exportateur.adresse if mouvement.pesee and mouvement.pesee.exportateur else '',
                        'telephone': mouvement.pesee.exportateur.telephone if mouvement.pesee and mouvement.pesee.exportateur else ''
                    }
                }
                
                # Traiter selon le sens (ENTREE/SORTIE) et utiliser la valeur absolue pour les totaux
                quantite = float(mouvement.quantite)
                if mouvement.sens == 'ENTREE':
                    mouvements_par_date[date_str]['entrees'].append(mouvement_data)
                    mouvements_par_date[date_str]['total_entrees'] += abs(quantite)  # Valeur absolue pour les totaux
                else:
                    mouvements_par_date[date_str]['sorties'].append(mouvement_data)
                    mouvements_par_date[date_str]['total_sorties'] += abs(quantite)  # Valeur absolue pour les totaux
                
                mouvements_par_date[date_str]['net_change'] = (
                    mouvements_par_date[date_str]['total_entrees'] - 
                    mouvements_par_date[date_str]['total_sorties']
                )
            
            # Calculer le stock initial et final pour chaque date
            logger.info(f"Dates trouvées dans le groupement: {list(mouvements_par_date.keys())}")
            for date_str, data in mouvements_par_date.items():
                logger.info(f"Traitement date {date_str}: entrées={data['total_entrees']}, sorties={data['total_sorties']}")
                # Calculer le stock initial (mouvements avant cette date)
                date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
                stock_initial = scope_mouvement_queryset(MouvementStock.objects.all(), request).filter(
                    date_mouvement__date__lt=date_obj
                ).aggregate(
                    total_entrees=Sum('quantite', filter=Q(sens='ENTREE')),
                    total_sorties=Sum('quantite', filter=Q(sens='SORTIE'))
                )
                
                entrees_initiales = float(stock_initial['total_entrees'] or 0)
                sorties_initiales = float(stock_initial['total_sorties'] or 0)
                data['stock_initial'] = entrees_initiales - sorties_initiales
                
                # Calculer le stock final
                data['stock_final'] = data['stock_initial'] + data['net_change']
            
            # Convertir en liste et filtrer les dates sans mouvements
            result = [
                data for data in mouvements_par_date.values() 
                if data['total_entrees'] > 0 or data['total_sorties'] > 0
            ]
            
            # Trier par date (plus récent en premier)
            result.sort(key=lambda x: x['date'], reverse=True)
            
            # Log pour debug
            logger.info(f"Mouvements quotidiens générés: {len(result)} dates")
            for item in result:
                logger.info(f"Date: {item['date']}, Entrées: {item['total_entrees']}, Sorties: {item['total_sorties']}")
            
            # Pagination
            page = int(request.query_params.get('page', 1))
            page_size = int(request.query_params.get('page_size', 10))
            
            start_index = (page - 1) * page_size
            end_index = start_index + page_size
            
            paginated_result = result[start_index:end_index]
            
            return success_response(
                f"Mouvements quotidiens récupérés pour la période {date_debut} à {date_fin}",
                {
                    'mouvements_quotidiens': paginated_result,
                    'pagination': {
                        'page': page,
                        'page_size': page_size,
                        'total': len(result),
                        'total_pages': (len(result) + page_size - 1) // page_size,
                        'has_next': end_index < len(result),
                        'has_previous': page > 1
                    }
                }
            )
            
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des mouvements quotidiens: {str(e)}")
            return error_response(f"Erreur lors de la récupération des mouvements quotidiens: {str(e)}")
    
    @action(detail=False, methods=['get'], url_path='rapport-mensuel')
    def rapport_mensuel(self, request):
        """Rapport mensuel par produit avec toutes les relations."""
        try:
            annee = request.query_params.get('annee', datetime.now().year)
            
            # Récupérer les mouvements de l'année avec toutes les relations (exclure les quantités nulles)
            mouvements = scope_mouvement_queryset(MouvementStock.objects.all(), request).filter(
                date_mouvement__year=annee
            ).exclude(
                quantite=0  # Exclure les mouvements avec quantité = 0 (inclure positifs et négatifs)
            ).select_related(
                'produit', 'pesee', 'pesee__camion', 'pesee__chauffeur', 
                'pesee__fournisseur', 'pesee__client', 'pesee__exportateur',
                'magasin_source', 'magasin_destination', 'operateur'
            )
            
            # Grouper par produit
            produits_data = defaultdict(lambda: {
                'produit_id': 0,
                'produit_nom': '',
                'magasin_nom': '',
                'entrees': 0,
                'sorties': 0,
                'stock_initial': 0,
                'stock_final': 0,
                'variation': 0
            })
            
            for mouvement in mouvements:
                produit_key = f"{mouvement.produit.id}_{mouvement.magasin_destination.id if mouvement.magasin_destination else 'unknown'}"
                
                if produits_data[produit_key]['produit_id'] == 0:
                    produits_data[produit_key]['produit_id'] = mouvement.produit.id
                    produits_data[produit_key]['produit_nom'] = mouvement.produit.nom if mouvement.produit else 'Produit inconnu'
                    produits_data[produit_key]['magasin_nom'] = mouvement.magasin_destination.nom if mouvement.magasin_destination else 'Magasin inconnu'
                    
                    # Calculer le stock initial (mouvements avant l'année courante)
                    stock_initial = scope_mouvement_queryset(MouvementStock.objects.all(), request).filter(
                        produit=mouvement.produit,
                        magasin_destination=mouvement.magasin_destination,
                        date_mouvement__year__lt=annee
                    ).aggregate(
                        total_entrees=Sum('quantite', filter=Q(sens='ENTREE')),
                        total_sorties=Sum('quantite', filter=Q(sens='SORTIE'))
                    )
                    
                    entrees_initiales = float(stock_initial['total_entrees'] or 0)
                    sorties_initiales = float(stock_initial['total_sorties'] or 0)
                    produits_data[produit_key]['stock_initial'] = entrees_initiales - sorties_initiales
                
                if mouvement.sens == 'ENTREE':
                    produits_data[produit_key]['entrees'] += float(mouvement.quantite)
                else:
                    produits_data[produit_key]['sorties'] += float(mouvement.quantite)
                
                produits_data[produit_key]['variation'] = (
                    produits_data[produit_key]['entrees'] - 
                    produits_data[produit_key]['sorties']
                )
                
                # Calculer le stock final
                produits_data[produit_key]['stock_final'] = (
                    produits_data[produit_key]['stock_initial'] + 
                    produits_data[produit_key]['variation']
                )
            
            # Convertir en liste
            result = list(produits_data.values())
            
            return success_response(
                f"Rapport mensuel récupéré pour l'année {annee}",
                {'stocks_par_produit': result}
            )
            
        except Exception as e:
            logger.error(f"Erreur lors de la récupération du rapport mensuel: {str(e)}")
            return error_response(f"Erreur lors de la récupération du rapport mensuel: {str(e)}")
    
    @action(detail=False, methods=['get'], url_path='enregistrements-detailles')
    def enregistrements_detailles(self, request):
        """Enregistrements détaillés avec toutes les relations."""
        try:
            date_debut = request.query_params.get('date_debut')
            date_fin = request.query_params.get('date_fin')
            
            if not date_debut or not date_fin:
                return error_response("Les paramètres date_debut et date_fin sont requis")
            
            # Convertir les dates
            date_debut = datetime.strptime(date_debut, '%Y-%m-%d').date()
            date_fin = datetime.strptime(date_fin, '%Y-%m-%d').date()
            
            # Récupérer les mouvements avec toutes les relations (exclure les quantités nulles)
            mouvements = scope_mouvement_queryset(MouvementStock.objects.all(), request).filter(
                date_mouvement__date__range=[date_debut, date_fin]
            ).exclude(
                quantite=0  # Exclure les mouvements avec quantité = 0 (inclure positifs et négatifs)
            ).select_related(
                'produit', 'pesee', 'pesee__camion', 'pesee__chauffeur', 
                'pesee__fournisseur', 'pesee__client', 'pesee__exportateur',
                'magasin_source', 'magasin_destination', 'operateur'
            ).order_by('-date_mouvement')
            
            # Convertir en format détaillé avec calcul des cumuls
            # Les mouvements sont triés par date décroissante, on doit inverser pour calculer le cumul
            mouvements_list = list(mouvements)
            mouvements_list.reverse()  # Inverser pour commencer par les plus anciens
            
            result = []
            cumulative_weight = 0
            cumulative_bags = 0
            
            for mouvement in mouvements_list:
                record = {
                    'id': mouvement.id,
                    'reference': mouvement.reference,
                    'date_mouvement': mouvement.date_mouvement.strftime('%Y-%m-%d %H:%M'),
                    'produit': {
                        'id': mouvement.produit.id if mouvement.produit else 0,
                        'nom': mouvement.produit.nom if mouvement.produit else 'Produit inconnu',
                        'code': mouvement.produit.code if mouvement.produit else '',
                        'type': mouvement.produit.type if mouvement.produit else ''
                    },
                    'sens': mouvement.sens,
                    'sens_display': mouvement.get_sens_display(),
                    'quantite': float(mouvement.quantite),
                    'magasin_source': {
                        'id': mouvement.magasin_source.id if mouvement.magasin_source else 0,
                        'nom': mouvement.magasin_source.nom if mouvement.magasin_source else '',
                        'code': mouvement.magasin_source.code if mouvement.magasin_source else ''
                    } if mouvement.magasin_source else None,
                    'magasin_destination': {
                        'id': mouvement.magasin_destination.id if mouvement.magasin_destination else 0,
                        'nom': mouvement.magasin_destination.nom if mouvement.magasin_destination else '',
                        'code': mouvement.magasin_destination.code if mouvement.magasin_destination else ''
                    } if mouvement.magasin_destination else None,
                    'pesee': {
                        'id': mouvement.pesee.id if mouvement.pesee else 0,
                        'reference': mouvement.pesee.reference if mouvement.pesee else '',
                        'date_heure': mouvement.pesee.date_heure.strftime('%Y-%m-%d %H:%M') if mouvement.pesee and mouvement.pesee.date_heure else '',
                        'poids_net': float(mouvement.pesee.poids_net) if mouvement.pesee and mouvement.pesee.poids_net else 0,
                        'nombre_sacs': mouvement.pesee.nb_sacs_acceptes if mouvement.pesee else 0
                    } if mouvement.pesee else None,
                    # Informations du véhicule
                    'camion': {
                        'id': mouvement.pesee.camion.id if mouvement.pesee and mouvement.pesee.camion else 0,
                        'immatriculation': mouvement.pesee.camion.immatriculation if mouvement.pesee and mouvement.pesee.camion else '',
                        'marque': mouvement.pesee.camion.marque if mouvement.pesee and mouvement.pesee.camion else '',
                        'modele': mouvement.pesee.camion.modele if mouvement.pesee and mouvement.pesee.camion else ''
                    } if mouvement.pesee and mouvement.pesee.camion else None,
                    # Informations du chauffeur
                    'chauffeur': {
                        'id': mouvement.pesee.chauffeur.id if mouvement.pesee and mouvement.pesee.chauffeur else 0,
                        'nom': mouvement.pesee.chauffeur.nom if mouvement.pesee and mouvement.pesee.chauffeur else '',
                        'prenom': mouvement.pesee.chauffeur.prenom if mouvement.pesee and mouvement.pesee.chauffeur else '',
                        'telephone': mouvement.pesee.chauffeur.telephone if mouvement.pesee and mouvement.pesee.chauffeur else ''
                    } if mouvement.pesee and mouvement.pesee.chauffeur else None,
                    # Informations du fournisseur
                    'fournisseur': {
                        'id': mouvement.pesee.fournisseur.id if mouvement.pesee and mouvement.pesee.fournisseur else 0,
                        'nom': mouvement.pesee.fournisseur.nom if mouvement.pesee and mouvement.pesee.fournisseur else '',
                        'adresse': mouvement.pesee.fournisseur.adresse if mouvement.pesee and mouvement.pesee.fournisseur else '',
                        'telephone': mouvement.pesee.fournisseur.contact if mouvement.pesee and mouvement.pesee.fournisseur else ''
                    } if mouvement.pesee and mouvement.pesee.fournisseur else None,
                    # Informations du client
                    'client': {
                        'id': mouvement.pesee.client.id if mouvement.pesee and mouvement.pesee.client else 0,
                        'nom': mouvement.pesee.client.nom if mouvement.pesee and mouvement.pesee.client else '',
                        'adresse': mouvement.pesee.client.adresse if mouvement.pesee and mouvement.pesee.client else '',
                        'telephone': mouvement.pesee.client.telephone if mouvement.pesee and mouvement.pesee.client else ''
                    } if mouvement.pesee and mouvement.pesee.client else None,
                    # Informations de l'exportateur
                    'exportateur': {
                        'id': mouvement.pesee.exportateur.id if mouvement.pesee and mouvement.pesee.exportateur else 0,
                        'nom': mouvement.pesee.exportateur.nom if mouvement.pesee and mouvement.pesee.exportateur else '',
                        'adresse': mouvement.pesee.exportateur.adresse if mouvement.pesee and mouvement.pesee.exportateur else '',
                        'telephone': mouvement.pesee.exportateur.telephone if mouvement.pesee and mouvement.pesee.exportateur else ''
                    } if mouvement.pesee and mouvement.pesee.exportateur else None,
                    'operateur': {
                        'id': mouvement.operateur.id if mouvement.operateur else 0,
                        'nom': mouvement.operateur.get_full_name() or mouvement.operateur.username if mouvement.operateur else 'Utilisateur inconnu',
                        'username': mouvement.operateur.username if mouvement.operateur else ''
                    } if mouvement.operateur else None,
                    'type_sortie': mouvement.type_sortie,
                    'type_sortie_display': mouvement.get_type_sortie_display() if mouvement.type_sortie else None,
                    'observations': mouvement.observations or '',
                    'numero_lot': mouvement.numero_lot or '',
                    'numero_transfert': mouvement.numero_transfert or '',
                    'created_at': mouvement.created_at.strftime('%Y-%m-%d %H:%M:%S')
                }
                
                # Calculer les cumuls
                poids_net = float(mouvement.pesee.poids_net) if mouvement.pesee and mouvement.pesee.poids_net else 0
                nombre_sacs = mouvement.pesee.nb_sacs_acceptes if mouvement.pesee else 0
                
                if mouvement.sens == 'ENTREE':
                    cumulative_weight += poids_net
                    cumulative_bags += nombre_sacs
                else:  # SORTIE
                    cumulative_weight -= poids_net
                    cumulative_bags -= nombre_sacs
                
                # Ajouter les cumuls au record
                record['cumulative_weight'] = cumulative_weight
                record['cumulative_bags'] = cumulative_bags
                
                result.append(record)
            
            # Inverser le résultat pour afficher les plus récents en premier (ordre décroissant)
            result.reverse()
            
            # Pagination
            page = int(request.query_params.get('page', 1))
            page_size = int(request.query_params.get('page_size', 20))
            
            start_index = (page - 1) * page_size
            end_index = start_index + page_size
            
            paginated_result = result[start_index:end_index]
            
            return success_response(
                f"Enregistrements détaillés récupérés pour la période {date_debut} à {date_fin}",
                {
                    'enregistrements': paginated_result,
                    'pagination': {
                        'page': page,
                        'page_size': page_size,
                        'total': len(result),
                        'total_pages': (len(result) + page_size - 1) // page_size,
                        'has_next': end_index < len(result),
                        'has_previous': page > 1
                    }
                }
            )
            
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des enregistrements détaillés: {str(e)}")
            return error_response(f"Erreur lors de la récupération des enregistrements détaillés: {str(e)}")
