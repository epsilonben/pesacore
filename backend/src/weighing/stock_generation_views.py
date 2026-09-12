"""
Vues pour la génération de stocks à partir des pesées.
"""
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from django.core.management import call_command
from django.utils import timezone
from django.db.models import Q, Sum
from decimal import Decimal
import uuid
import io
import sys
from contextlib import redirect_stdout

from .models import Pesee, Stock, MouvementStock, Magasin, Produit, StatutPesee
from .stock_serializers import StockSerializer, MouvementStockSerializer
from core.utils.responses import success_response, error_response
import logging

logger = logging.getLogger(__name__)


class StockGenerationMixin:
    """Mixin pour les fonctionnalités de génération de stocks."""
    
    @action(detail=False, methods=['post'], url_path='generate-from-pesees')
    def generate_from_pesees(self, request):
        """
        Génère des mouvements de stock et des stocks à partir des pesées complètes.
        
        POST /api/v1/weighing/api/stocks/generate-from-pesees/
        """
        try:
            # Paramètres de la requête
            site_id = request.data.get('site_id')
            magasin_id = request.data.get('magasin_id')
            force = request.data.get('force', False)
            dry_run = request.data.get('dry_run', False)
            
            # Validation des paramètres
            if site_id and not isinstance(site_id, int):
                return error_response("site_id doit être un entier")
            
            if magasin_id and not isinstance(magasin_id, int):
                return error_response("magasin_id doit être un entier")
            
            # Préparer les arguments pour la commande
            cmd_args = []
            if site_id:
                cmd_args.extend(['--site-id', str(site_id)])
            if magasin_id:
                cmd_args.extend(['--magasin-id', str(magasin_id)])
            if force:
                cmd_args.append('--force')
            if dry_run:
                cmd_args.append('--dry-run')
            
            # Capturer la sortie de la commande
            output = io.StringIO()
            
            try:
                with redirect_stdout(output):
                    call_command('generate_stock_from_pesees', *cmd_args)
                
                command_output = output.getvalue()
                
                # Analyser la sortie pour extraire les statistiques
                stats = self._parse_command_output(command_output)
                
                return success_response({
                    'message': 'Génération des stocks terminée avec succès',
                    'output': command_output,
                    'statistics': stats,
                    'dry_run': dry_run
                })
                
            except Exception as e:
                logger.error(f"Erreur lors de l'exécution de la commande: {str(e)}")
                return error_response(f"Erreur lors de la génération: {str(e)}")
                
        except Exception as e:
            logger.error(f"Erreur dans generate_from_pesees: {str(e)}")
            return error_response(f"Erreur interne: {str(e)}")
    
    def _parse_command_output(self, output):
        """Parse la sortie de la commande pour extraire les statistiques."""
        stats = {
            'stocks_created': 0,
            'stocks_updated': 0,
            'mouvements_created': 0,
            'errors': 0
        }
        
        lines = output.split('\n')
        for line in lines:
            if 'Stocks créés:' in line:
                try:
                    stats['stocks_created'] = int(line.split(':')[1].strip())
                except (ValueError, IndexError):
                    pass
            elif 'Stocks mis à jour:' in line:
                try:
                    stats['stocks_updated'] = int(line.split(':')[1].strip())
                except (ValueError, IndexError):
                    pass
            elif 'Mouvements créés:' in line:
                try:
                    stats['mouvements_created'] = int(line.split(':')[1].strip())
                except (ValueError, IndexError):
                    pass
            elif 'Erreurs:' in line:
                try:
                    stats['errors'] = int(line.split(':')[1].strip())
                except (ValueError, IndexError):
                    pass
        
        return stats
    
    @action(detail=False, methods=['get'], url_path='generation-status')
    def generation_status(self, request):
        """
        Retourne le statut de génération des stocks.
        
        GET /api/v1/weighing/api/stocks/generation-status/
        """
        try:
            site_id = request.query_params.get('site_id')
            
            # Compter les pesées complètes
            pesees_query = Pesee.objects.filter(
                statut=StatutPesee.COMPLETEE,
                poids_net__gt=0,
                produit__isnull=False
            )
            
            if site_id:
                pesees_query = pesees_query.filter(site_id=site_id)
            
            pesees_count = pesees_query.count()
            
            # Compter les stocks existants
            stocks_query = Stock.objects.all()
            if site_id:
                stocks_query = stocks_query.filter(magasin__site_id=site_id)
            
            stocks_count = stocks_query.count()
            
            # Compter les mouvements existants
            mouvements_query = MouvementStock.objects.all()
            if site_id:
                mouvements_query = mouvements_query.filter(
                    Q(magasin_source__site_id=site_id) | 
                    Q(magasin_destination__site_id=site_id)
                )
            
            mouvements_count = mouvements_query.count()
            
            # Calculer les statistiques de stock
            total_stock = stocks_query.aggregate(
                total=Sum('stock_actuel')
            )['total'] or 0
            
            return success_response({
                'pesees_completes': pesees_count,
                'stocks_existants': stocks_count,
                'mouvements_existants': mouvements_count,
                'total_stock_kg': float(total_stock),
                'ready_for_generation': pesees_count > 0
            })
            
        except Exception as e:
            logger.error(f"Erreur dans generation_status: {str(e)}")
            return error_response(f"Erreur interne: {str(e)}")
    
    @action(detail=False, methods=['post'], url_path='reset-stocks')
    def reset_stocks(self, request):
        """
        Remet à zéro tous les stocks et mouvements (ATTENTION: DESTRUCTIF).
        
        POST /api/v1/weighing/api/stocks/reset-stocks/
        """
        try:
            # Vérifier que l'utilisateur a les permissions
            if not request.user.is_staff:
                return error_response("Permission refusée", status.HTTP_403_FORBIDDEN)
            
            site_id = request.data.get('site_id')
            confirm = request.data.get('confirm', False)
            
            if not confirm:
                return error_response("Confirmation requise pour cette action destructive")
            
            with transaction.atomic():
                # Supprimer les mouvements
                mouvements_query = MouvementStock.objects.all()
                if site_id:
                    mouvements_query = mouvements_query.filter(
                        Q(magasin_source__site_id=site_id) | 
                        Q(magasin_destination__site_id=site_id)
                    )
                
                mouvements_count = mouvements_query.count()
                mouvements_query.delete()
                
                # Supprimer les stocks
                stocks_query = Stock.objects.all()
                if site_id:
                    stocks_query = stocks_query.filter(magasin__site_id=site_id)
                
                stocks_count = stocks_query.count()
                stocks_query.delete()
                
                return success_response({
                    'message': 'Stocks et mouvements supprimés avec succès',
                    'stocks_deleted': stocks_count,
                    'mouvements_deleted': mouvements_count
                })
                
        except Exception as e:
            logger.error(f"Erreur dans reset_stocks: {str(e)}")
            return error_response(f"Erreur interne: {str(e)}")
