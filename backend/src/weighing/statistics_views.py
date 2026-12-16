"""
Views pour les statistiques des pesées.
"""
import logging

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ViewSet
from core.tenant_context import scope_queryset
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from django.db.models import Count, Sum, Avg, Q, F
from django.utils import timezone
from datetime import datetime, timedelta, date
from .models import Pesee, Produit, Chauffeur, Client, Fournisseur, Transporteur, Exportateur, Camion, StatutPesee, AnalyseQualite
from .export_utils import ReportExporter
from .serializers import (
    StatisticsSerializer, TimeSeriesDataSerializer, ProductStatisticsSerializer,
    ClientStatisticsSerializer, DriverStatisticsSerializer, VehicleStatisticsSerializer,
    SupplierStatisticsSerializer, TransporterStatisticsSerializer, ExporterStatisticsSerializer,
    ReportDataSerializer, PredefinedReportSerializer
)

logger = logging.getLogger(__name__)


STATS_QUERY_PARAMS = [
    OpenApiParameter('start_date', str, OpenApiParameter.QUERY),
    OpenApiParameter('end_date', str, OpenApiParameter.QUERY),
    OpenApiParameter('type_pesee', str, OpenApiParameter.QUERY),
    OpenApiParameter('status', str, OpenApiParameter.QUERY),
    OpenApiParameter('statut', str, OpenApiParameter.QUERY),
    OpenApiParameter('product_id', int, OpenApiParameter.QUERY),
    OpenApiParameter('produit', int, OpenApiParameter.QUERY),
]


@extend_schema_view(
    general_stats=extend_schema(parameters=STATS_QUERY_PARAMS, responses=StatisticsSerializer),
    time_series=extend_schema(parameters=STATS_QUERY_PARAMS, responses=TimeSeriesDataSerializer(many=True)),
    product_stats=extend_schema(parameters=STATS_QUERY_PARAMS, responses=ProductStatisticsSerializer(many=True)),
    client_stats=extend_schema(parameters=STATS_QUERY_PARAMS, responses=ClientStatisticsSerializer(many=True)),
    driver_stats=extend_schema(parameters=STATS_QUERY_PARAMS, responses=DriverStatisticsSerializer(many=True)),
    vehicle_stats=extend_schema(parameters=STATS_QUERY_PARAMS, responses=VehicleStatisticsSerializer(many=True)),
    supplier_stats=extend_schema(parameters=STATS_QUERY_PARAMS, responses=SupplierStatisticsSerializer(many=True)),
    transporter_stats=extend_schema(parameters=STATS_QUERY_PARAMS, responses=TransporterStatisticsSerializer(many=True)),
    exporter_stats=extend_schema(parameters=STATS_QUERY_PARAMS, responses=ExporterStatisticsSerializer(many=True)),
    predefined_reports=extend_schema(responses=PredefinedReportSerializer(many=True)),
    custom_report=extend_schema(request=ReportDataSerializer, responses=ReportDataSerializer),
    export_report=extend_schema(request=ReportDataSerializer, responses=ReportDataSerializer),
)
class StatisticsViewSet(ViewSet):
    """ViewSet pour les statistiques des pesées."""
    permission_classes = [IsAuthenticated]
    serializer_class = StatisticsSerializer

    def _scoped_pesees(self, request):
        queryset = Pesee.objects.all()
        if getattr(self, 'swagger_fake_view', False):
            return queryset.none()
        return scope_queryset(queryset, request)

    def _apply_common_filters(self, queryset, request):
        """Applique les filtres communs (période + acteurs + type)."""
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        type_pesee = request.query_params.get('type_pesee')
        status = request.query_params.get('status') or request.query_params.get('statut')
        product_id = request.query_params.get('product_id') or request.query_params.get('produit')
        client_id = request.query_params.get('client_id') or request.query_params.get('client')
        fournisseur_id = request.query_params.get('fournisseur_id') or request.query_params.get('fournisseur')
        magasin_id = request.query_params.get('magasin_id') or request.query_params.get('magasin')
        transporteur_id = request.query_params.get('transporteur_id') or request.query_params.get('transporteur')
        exportateur_id = request.query_params.get('exportateur_id') or request.query_params.get('exportateur')

        if start_date:
            queryset = queryset.filter(date_heure__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date_heure__date__lte=end_date)
        if type_pesee:
            queryset = queryset.filter(type_pesee__iexact=type_pesee)
        if status:
            queryset = queryset.filter(statut=status)
        if product_id:
            queryset = queryset.filter(produit_id=product_id)
        if client_id:
            queryset = queryset.filter(client_id=client_id)
        if fournisseur_id:
            queryset = queryset.filter(fournisseur_id=fournisseur_id)
        if magasin_id:
            queryset = queryset.filter(magasin_id=magasin_id)
        if transporteur_id:
            queryset = queryset.filter(transporteur_id=transporteur_id)
        if exportateur_id:
            queryset = queryset.filter(exportateur_id=exportateur_id)
        return queryset

    @action(detail=False, methods=['get'])
    def general_stats(self, request):
        """Récupère les statistiques générales des pesées."""
        try:
            queryset = self._apply_common_filters(self._scoped_pesees(request), request)
            
            # Calculer les statistiques
            total_pesées = queryset.count()
            # Pesées en cours : inclure tous les statuts non terminés
            pesées_en_cours = queryset.filter(
                statut__in=[
                    StatutPesee.EN_COURS,
                    StatutPesee.EN_ATTENTE_TARE,
                    StatutPesee.BRUT_ENREGISTRE,
                    StatutPesee.TARE_ENREGISTREE
                ]
            ).count()
            pesées_complétées = queryset.filter(statut=StatutPesee.COMPLETEE).count()
            pesées_refoulées = queryset.filter(statut=StatutPesee.REFOULEE).count()
            pesées_en_attente = queryset.filter(statut=StatutPesee.EN_ATTENTE_TARE).count()
            
            # Statistiques de poids - Filtrer les pesées avec poids_brut non null pour les calculs
            # Note: pour les pesées inversées, poids_brut peut être NULL initialement
            poids_stats = queryset.aggregate(
                poids_total_brut=Sum('poids_brut'),
                poids_total_net=Sum('poids_net'),
                poids_moyen_brut=Avg('poids_brut'),
                poids_moyen_net=Avg('poids_net')
            )
            
            # Convertir None en 0 pour éviter les erreurs de sérialisation
            # Gérer les valeurs Decimal de manière sécurisée
            from decimal import Decimal, InvalidOperation
            
            def safe_decimal(value):
                """Normalise un agrégat SQL en Decimal quantifié pour la sérialisation."""
                if value is None:
                    return Decimal('0.00')
                try:
                    if not isinstance(value, Decimal):
                        value = Decimal(str(value))
                    return value.quantize(Decimal('0.01'))
                except (InvalidOperation, ValueError, TypeError):
                    return Decimal('0.00')
            
            stats_data = {
                'total_pesees': total_pesées,
                'pesees_en_cours': pesées_en_cours,
                'pesees_completees': pesées_complétées,
                'pesees_refoulees': pesées_refoulées,
                'pesees_en_attente': pesées_en_attente,
                'poids_total_brut': safe_decimal(poids_stats['poids_total_brut']),
                'poids_total_net': safe_decimal(poids_stats['poids_total_net']),
                'poids_moyen_brut': safe_decimal(poids_stats['poids_moyen_brut']),
                'poids_moyen_net': safe_decimal(poids_stats['poids_moyen_net']),
            }
            
            serializer = StatisticsSerializer(data=stats_data)
            if not serializer.is_valid():
                logger.warning('StatisticsSerializer invalid: %s', serializer.errors)
                return Response({
                    'success': True,
                    'data': stats_data,
                    'message': 'Statistiques récupérées (format simplifié)',
                })
            return Response({
                'success': True,
                'data': serializer.data,
                'message': 'Statistiques récupérées avec succès'
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors de la récupération des statistiques: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def time_series(self, request):
        """Récupère les données de série temporelle pour les graphiques."""
        try:
            # Paramètres
            period = request.query_params.get('period', 'day')  # day, week, month, year
            start_date = request.query_params.get('start_date')
            end_date = request.query_params.get('end_date')
            
            # Dates par défaut si non fournies
            if not end_date:
                end_date_obj = timezone.now().date()
            else:
                end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date()
                
            if not start_date:
                if period == 'day':
                    start_date_obj = end_date_obj
                elif period == 'week':
                    start_date_obj = end_date_obj - timedelta(days=7)
                elif period == 'month':
                    start_date_obj = end_date_obj - timedelta(days=30)
                elif period == 'year':
                    start_date_obj = end_date_obj - timedelta(days=365)
            else:
                start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
            
            # Générer les dates selon la période
            dates = []
            current_date = start_date_obj
            
            while current_date <= end_date_obj:
                dates.append(current_date)
                # Pour les statistiques, générer toutes les dates de la période
                current_date += timedelta(days=1)
            
            # Récupérer les données pour chaque date
            time_series_data = []
            print(f"🔍 Génération de {len(dates)} dates pour la période {start_date_obj} à {end_date_obj}")
            
            base_qs = self._apply_common_filters(self._scoped_pesees(request), request)

            for date_obj in dates:
                pesées_du_jour = base_qs.filter(date_heure__date=date_obj)
                
                total = pesées_du_jour.count()
                completed = pesées_du_jour.filter(statut=StatutPesee.COMPLETEE).count()
                rejected = pesées_du_jour.filter(statut=StatutPesee.REFOULEE).count()
                # Pesées en cours : inclure tous les statuts non terminés
                in_progress = pesées_du_jour.filter(
                    statut__in=[
                        StatutPesee.EN_COURS,
                        StatutPesee.EN_ATTENTE_TARE,
                        StatutPesee.BRUT_ENREGISTRE,
                        StatutPesee.TARE_ENREGISTREE
                    ]
                ).count()
                weight_total = pesées_du_jour.aggregate(total=Sum('poids_brut'))['total'] or 0
                
                print(f"📅 Date {date_obj}: {total} pesées (complétées: {completed}, refoulées: {rejected}, en cours: {in_progress})")
                
                time_series_data.append({
                    'date': date_obj,
                    'total': total,
                    'completed': completed,
                    'rejected': rejected,
                    'in_progress': in_progress,
                    'weight_total': weight_total
                })
            
            # Filtrer les dates avec des pesées (optionnel)
            filter_empty = request.query_params.get('filter_empty', 'false').lower() == 'true'
            if filter_empty:
                time_series_data = [item for item in time_series_data if item['total'] > 0]
                print(f"🔍 Après filtrage: {len(time_series_data)} dates avec des pesées")
            
            serializer = TimeSeriesDataSerializer(time_series_data, many=True)
            return Response({
                'success': True,
                'data': serializer.data,
                'message': 'Données de série temporelle récupérées avec succès'
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors de la récupération des données temporelles: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def product_stats(self, request):
        """Récupère les statistiques par produit."""
        try:
            queryset = self._apply_common_filters(self._scoped_pesees(request).select_related('produit'), request)
            
            # Grouper par produit
            product_stats = queryset.values(
                'produit__nom', 'produit__type'
            ).annotate(
                total_pesées=Count('id'),
                poids_total=Sum('poids_brut'),
                poids_moyen=Avg('poids_brut'),
                completed_count=Count('id', filter=Q(statut=StatutPesee.COMPLETEE))
            ).order_by('-total_pesées')
            
            # Calculer le taux de complétion
            stats_data = []
            for stat in product_stats:
                taux_complétion = (stat['completed_count'] / stat['total_pesées'] * 100) if stat['total_pesées'] > 0 else 0
                stats_data.append({
                    'produit_nom': stat['produit__nom'],
                    'produit_type': stat['produit__type'],
                    'total_pesées': stat['total_pesées'],
                    'poids_total': stat['poids_total'] or 0,
                    'poids_moyen': stat['poids_moyen'] or 0,
                    'taux_complétion': round(taux_complétion, 2)
                })
            
            serializer = ProductStatisticsSerializer(stats_data, many=True)
            return Response({
                'success': True,
                'data': serializer.data,
                'message': 'Statistiques par produit récupérées avec succès'
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors de la récupération des statistiques par produit: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def client_stats(self, request):
        """Récupère les statistiques par client."""
        try:
            queryset = self._apply_common_filters(self._scoped_pesees(request).select_related('client'), request)
            
            client_stats = queryset.values('client__nom').annotate(
                total_pesées=Count('id'),
                poids_total=Sum('poids_brut'),
                poids_moyen=Avg('poids_brut'),
                completed_count=Count('id', filter=Q(statut=StatutPesee.COMPLETEE))
            ).order_by('-total_pesées')
            
            stats_data = []
            for stat in client_stats:
                taux_complétion = (stat['completed_count'] / stat['total_pesées'] * 100) if stat['total_pesées'] > 0 else 0
                stats_data.append({
                    'client_nom': stat['client__nom'],
                    'total_pesées': stat['total_pesées'],
                    'poids_total': stat['poids_total'] or 0,
                    'poids_moyen': stat['poids_moyen'] or 0,
                    'taux_complétion': round(taux_complétion, 2)
                })
            
            serializer = ClientStatisticsSerializer(stats_data, many=True)
            return Response({
                'success': True,
                'data': serializer.data,
                'message': 'Statistiques par client récupérées avec succès'
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors de la récupération des statistiques par client: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def driver_stats(self, request):
        """Récupère les statistiques par chauffeur."""
        try:
            start_date = request.query_params.get('start_date')
            end_date = request.query_params.get('end_date')
            
            queryset = self._scoped_pesees(request).select_related('chauffeur')
            if start_date:
                queryset = queryset.filter(date_heure__date__gte=start_date)
            if end_date:
                queryset = queryset.filter(date_heure__date__lte=end_date)
            
            driver_stats = queryset.values(
                'chauffeur__nom', 'chauffeur__prenom'
            ).annotate(
                total_pesées=Count('id'),
                poids_total=Sum('poids_brut'),
                poids_moyen=Avg('poids_brut'),
                completed_count=Count('id', filter=Q(statut=StatutPesee.COMPLETEE))
            ).order_by('-total_pesées')
            
            stats_data = []
            for stat in driver_stats:
                taux_complétion = (stat['completed_count'] / stat['total_pesées'] * 100) if stat['total_pesées'] > 0 else 0
                stats_data.append({
                    'chauffeur_nom': stat['chauffeur__nom'],
                    'chauffeur_prénom': stat['chauffeur__prenom'],
                    'total_pesées': stat['total_pesées'],
                    'poids_total': stat['poids_total'] or 0,
                    'poids_moyen': stat['poids_moyen'] or 0,
                    'taux_complétion': round(taux_complétion, 2)
                })
            
            serializer = DriverStatisticsSerializer(stats_data, many=True)
            return Response({
                'success': True,
                'data': serializer.data,
                'message': 'Statistiques par chauffeur récupérées avec succès'
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors de la récupération des statistiques par chauffeur: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def vehicle_stats(self, request):
        """Récupère les statistiques par véhicule."""
        try:
            start_date = request.query_params.get('start_date')
            end_date = request.query_params.get('end_date')
            
            queryset = self._scoped_pesees(request).select_related('camion')
            if start_date:
                queryset = queryset.filter(date_heure__date__gte=start_date)
            if end_date:
                queryset = queryset.filter(date_heure__date__lte=end_date)
            
            vehicle_stats = queryset.values(
                'camion__immatriculation', 'camion__marque', 'camion__modele'
            ).annotate(
                total_pesées=Count('id'),
                poids_total=Sum('poids_brut'),
                poids_moyen=Avg('poids_brut'),
                completed_count=Count('id', filter=Q(statut=StatutPesee.COMPLETEE))
            ).order_by('-total_pesées')
            
            stats_data = []
            for stat in vehicle_stats:
                taux_complétion = (stat['completed_count'] / stat['total_pesées'] * 100) if stat['total_pesées'] > 0 else 0
                stats_data.append({
                    'camion_immatriculation': stat['camion__immatriculation'],
                    'camion_marque': stat['camion__marque'],
                    'camion_modèle': stat['camion__modele'],
                    'total_pesées': stat['total_pesées'],
                    'poids_total': stat['poids_total'] or 0,
                    'poids_moyen': stat['poids_moyen'] or 0,
                    'taux_complétion': round(taux_complétion, 2)
                })
            
            serializer = VehicleStatisticsSerializer(stats_data, many=True)
            return Response({
                'success': True,
                'data': serializer.data,
                'message': 'Statistiques par véhicule récupérées avec succès'
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors de la récupération des statistiques par véhicule: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def supplier_stats(self, request):
        """Récupère les statistiques par fournisseur."""
        try:
            queryset = self._apply_common_filters(self._scoped_pesees(request).select_related('fournisseur'), request)
            
            supplier_stats = queryset.values('fournisseur__nom').annotate(
                total_pesées=Count('id'),
                poids_total=Sum('poids_brut'),
                poids_moyen=Avg('poids_brut'),
                completed_count=Count('id', filter=Q(statut=StatutPesee.COMPLETEE))
            ).order_by('-total_pesées')
            
            stats_data = []
            for stat in supplier_stats:
                taux_complétion = (stat['completed_count'] / stat['total_pesées'] * 100) if stat['total_pesées'] > 0 else 0
                stats_data.append({
                    'fournisseur_nom': stat['fournisseur__nom'],
                    'total_pesées': stat['total_pesées'],
                    'poids_total': stat['poids_total'] or 0,
                    'poids_moyen': stat['poids_moyen'] or 0,
                    'taux_complétion': round(taux_complétion, 2)
                })
            
            serializer = SupplierStatisticsSerializer(stats_data, many=True)
            return Response({
                'success': True,
                'data': serializer.data,
                'message': 'Statistiques par fournisseur récupérées avec succès'
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors de la récupération des statistiques par fournisseur: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def transporter_stats(self, request):
        """Récupère les statistiques par transporteur."""
        try:
            start_date = request.query_params.get('start_date')
            end_date = request.query_params.get('end_date')
            
            queryset = self._scoped_pesees(request).select_related('transporteur')
            if start_date:
                queryset = queryset.filter(date_heure__date__gte=start_date)
            if end_date:
                queryset = queryset.filter(date_heure__date__lte=end_date)
            
            transporter_stats = queryset.values('transporteur__nom').annotate(
                total_pesées=Count('id'),
                poids_total=Sum('poids_brut'),
                poids_moyen=Avg('poids_brut'),
                completed_count=Count('id', filter=Q(statut=StatutPesee.COMPLETEE))
            ).order_by('-total_pesées')
            
            stats_data = []
            for stat in transporter_stats:
                taux_complétion = (stat['completed_count'] / stat['total_pesées'] * 100) if stat['total_pesées'] > 0 else 0
                stats_data.append({
                    'transporteur_nom': stat['transporteur__nom'],
                    'total_pesées': stat['total_pesées'],
                    'poids_total': stat['poids_total'] or 0,
                    'poids_moyen': stat['poids_moyen'] or 0,
                    'taux_complétion': round(taux_complétion, 2)
                })
            
            serializer = TransporterStatisticsSerializer(stats_data, many=True)
            return Response({
                'success': True,
                'data': serializer.data,
                'message': 'Statistiques par transporteur récupérées avec succès'
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors de la récupération des statistiques par transporteur: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def exporter_stats(self, request):
        """Récupère les statistiques par exportateur."""
        try:
            start_date = request.query_params.get('start_date')
            end_date = request.query_params.get('end_date')
            
            queryset = self._scoped_pesees(request).select_related('exportateur')
            if start_date:
                queryset = queryset.filter(date_heure__date__gte=start_date)
            if end_date:
                queryset = queryset.filter(date_heure__date__lte=end_date)
            
            exporter_stats = queryset.values('exportateur__nom').annotate(
                total_pesées=Count('id'),
                poids_total=Sum('poids_brut'),
                poids_moyen=Avg('poids_brut'),
                completed_count=Count('id', filter=Q(statut=StatutPesee.COMPLETEE))
            ).order_by('-total_pesées')
            
            stats_data = []
            for stat in exporter_stats:
                taux_complétion = (stat['completed_count'] / stat['total_pesées'] * 100) if stat['total_pesées'] > 0 else 0
                stats_data.append({
                    'exportateur_nom': stat['exportateur__nom'],
                    'total_pesées': stat['total_pesées'],
                    'poids_total': stat['poids_total'] or 0,
                    'poids_moyen': stat['poids_moyen'] or 0,
                    'taux_complétion': round(taux_complétion, 2)
                })
            
            serializer = ExporterStatisticsSerializer(stats_data, many=True)
            return Response({
                'success': True,
                'data': serializer.data,
                'message': 'Statistiques par exportateur récupérées avec succès'
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors de la récupération des statistiques par exportateur: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['post'])
    def custom_report(self, request):
        """Génère un rapport personnalisé basé sur les critères fournis."""
        try:
            # Récupérer les paramètres du rapport
            title = request.data.get('title', 'Rapport Personnalisé')
            description = request.data.get('description', '')
            data_type = request.data.get('data_type', 'general')
            filters = request.data.get('filters', {})
            chart_type = request.data.get('chart_type', 'bar')
            
            # Construire le queryset de base
            queryset = self._scoped_pesees(request)
            
            # Appliquer les filtres
            if 'start_date' in filters:
                queryset = queryset.filter(date_heure__date__gte=filters['start_date'])
            if 'end_date' in filters:
                queryset = queryset.filter(date_heure__date__lte=filters['end_date'])
            if 'product_id' in filters:
                queryset = queryset.filter(produit_id=filters['product_id'])
            if 'client_id' in filters:
                queryset = queryset.filter(client_id=filters['client_id'])
            if 'status' in filters:
                queryset = queryset.filter(statut=filters['status'])
            
            # Générer les données selon le type
            if data_type == 'general':
                data = self._generate_general_report_data(queryset)
            elif data_type == 'product':
                data = self._generate_product_report_data(queryset)
            elif data_type == 'client':
                data = self._generate_client_report_data(queryset)
            elif data_type == 'quality_kor':
                data = self._generate_quality_kor_report_data(queryset)
            elif data_type == 'humidity':
                data = self._generate_humidity_report_data(queryset)
            elif data_type == 'time_series':
                data = self._generate_time_series_report_data(queryset, filters)
            else:
                data = []
            
            report_data = {
                'title': title,
                'description': description,
                'data_type': data_type,
                'filters': filters,
                'chart_type': chart_type,
                'data': data
            }
            
            serializer = ReportDataSerializer(report_data)
            return Response({
                'success': True,
                'data': serializer.data,
                'message': 'Rapport personnalisé généré avec succès'
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors de la génération du rapport personnalisé: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def predefined_reports(self, request):
        """Récupère la liste des rapports prédéfinis."""
        try:
            reports = [
                {
                    'id': 'daily_summary',
                    'name': 'Résumé Quotidien',
                    'description': 'Statistiques quotidiennes des pesées',
                    'category': 'quotidien',
                    'data': {'type': 'general', 'period': 'day'},
                    'created_at': timezone.now(),
                    'updated_at': timezone.now()
                },
                {
                    'id': 'weekly_summary',
                    'name': 'Résumé Hebdomadaire',
                    'description': 'Statistiques hebdomadaires des pesées',
                    'category': 'hebdomadaire',
                    'data': {'type': 'general', 'period': 'week'},
                    'created_at': timezone.now(),
                    'updated_at': timezone.now()
                },
                {
                    'id': 'monthly_summary',
                    'name': 'Résumé Mensuel',
                    'description': 'Statistiques mensuelles des pesées',
                    'category': 'mensuel',
                    'data': {'type': 'general', 'period': 'month'},
                    'created_at': timezone.now(),
                    'updated_at': timezone.now()
                },
                {
                    'id': 'product_analysis',
                    'name': 'Analyse par Produit',
                    'description': 'Analyse détaillée des pesées par produit',
                    'category': 'analyse',
                    'data': {'type': 'product'},
                    'created_at': timezone.now(),
                    'updated_at': timezone.now()
                },
                {
                    'id': 'client_analysis',
                    'name': 'Analyse par Client',
                    'description': 'Analyse détaillée des pesées par client',
                    'category': 'analyse',
                    'data': {'type': 'client'},
                    'created_at': timezone.now(),
                    'updated_at': timezone.now()
                },
                {
                    'id': 'quality_kor_analysis',
                    'name': 'Analyse par Qualité (KOR)',
                    'description': 'Analyse des pesées par niveau de qualité KOR',
                    'category': 'qualité',
                    'data': {'type': 'quality_kor'},
                    'created_at': timezone.now(),
                    'updated_at': timezone.now()
                },
                {
                    'id': 'humidity_analysis',
                    'name': 'Analyse par Taux d\'Humidité',
                    'description': 'Analyse des pesées par taux d\'humidité',
                    'category': 'qualité',
                    'data': {'type': 'humidity'},
                    'created_at': timezone.now(),
                    'updated_at': timezone.now()
                }
            ]
            
            serializer = PredefinedReportSerializer(reports, many=True)
            return Response({
                'success': True,
                'data': serializer.data,
                'message': 'Rapports prédéfinis récupérés avec succès'
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors de la récupération des rapports prédéfinis: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def _generate_general_report_data(self, queryset):
        """Génère les données pour un rapport général."""
        return {
            'total_pesées': queryset.count(),
            'pesées_complétées': queryset.filter(statut=StatutPesee.COMPLETEE).count(),
            'pesées_refoulées': queryset.filter(statut=StatutPesee.REFOULEE).count(),
            'pesées_en_cours': queryset.filter(
                statut__in=[
                    StatutPesee.EN_COURS,
                    StatutPesee.EN_ATTENTE_TARE,
                    StatutPesee.BRUT_ENREGISTRE,
                    StatutPesee.TARE_ENREGISTREE
                ]
            ).count(),
            'poids_total': queryset.aggregate(total=Sum('poids_brut'))['total'] or 0
        }

    def _generate_product_report_data(self, queryset):
        """Génère les données pour un rapport par produit."""
        return list(queryset.values('produit__nom').annotate(
            count=Count('id'),
            total_weight=Sum('poids_brut')
        ).order_by('-count'))

    def _generate_client_report_data(self, queryset):
        """Génère les données pour un rapport par client."""
        return list(queryset.values('client__nom').annotate(
            count=Count('id'),
            total_weight=Sum('poids_brut')
        ).order_by('-count'))

    def _generate_time_series_report_data(self, queryset, filters):
        """Génère les données pour un rapport de série temporelle."""
        period = filters.get('period', 'day')
        # Implémentation simplifiée - à étendre selon les besoins
        return list(queryset.extra(
            select={'date': f"DATE(date_heure)"}
        ).values('date').annotate(
            count=Count('id'),
            total_weight=Sum('poids_brut')
        ).order_by('date'))

    def _generate_quality_kor_report_data(self, queryset):
        """Génère les données pour un rapport par qualité KOR."""
        # Récupérer les pesées avec analyse qualité
        pesees_with_quality = queryset.filter(analyse_qualite__isnull=False)
        
        # Grouper par niveau de qualité
        quality_data = list(pesees_with_quality.values(
            'analyse_qualite__quality_level'
        ).annotate(
            count=Count('id'),
            total_weight=Sum('poids_brut'),
            avg_quality_score=Avg('analyse_qualite__quality_score')
        ).order_by('-count'))
        
        # Formater les données
        result = []
        for item in quality_data:
            quality_level = item['analyse_qualite__quality_level']
            if quality_level:
                # Récupérer le display name du niveau de qualité
                try:
                    quality_display = dict(AnalyseQualite.QUALITY_LEVEL_CHOICES).get(quality_level, quality_level)
                except:
                    quality_display = quality_level
                
                result.append({
                    'quality_level': quality_level,
                    'quality_level_display': quality_display,
                    'count': item['count'],
                    'total_weight': float(item['total_weight'] or 0),
                    'avg_quality_score': float(item['avg_quality_score'] or 0)
                })
        
        return result

    def _generate_humidity_report_data(self, queryset):
        """Génère les données pour un rapport par taux d'humidité."""
        # Récupérer les pesées avec analyse qualité
        pesees_with_quality = queryset.filter(analyse_qualite__isnull=False)
        
        # Créer des tranches d'humidité
        humidity_ranges = [
            (0, 10, '0-10%'),
            (10, 15, '10-15%'),
            (15, 20, '15-20%'),
            (20, 25, '20-25%'),
            (25, 100, '25%+')
        ]
        
        result = []
        for min_hum, max_hum, label in humidity_ranges:
            if max_hum == 100:
                # Dernière tranche : >= min_hum
                count = pesees_with_quality.filter(
                    analyse_qualite__humidite__gte=min_hum
                ).count()
                total_weight = pesees_with_quality.filter(
                    analyse_qualite__humidite__gte=min_hum
                ).aggregate(total=Sum('poids_brut'))['total'] or 0
                avg_humidity = pesees_with_quality.filter(
                    analyse_qualite__humidite__gte=min_hum
                ).aggregate(avg=Avg('analyse_qualite__humidite'))['avg'] or 0
            else:
                # Tranches normales : >= min_hum et < max_hum
                count = pesees_with_quality.filter(
                    analyse_qualite__humidite__gte=min_hum,
                    analyse_qualite__humidite__lt=max_hum
                ).count()
                total_weight = pesees_with_quality.filter(
                    analyse_qualite__humidite__gte=min_hum,
                    analyse_qualite__humidite__lt=max_hum
                ).aggregate(total=Sum('poids_brut'))['total'] or 0
                avg_humidity = pesees_with_quality.filter(
                    analyse_qualite__humidite__gte=min_hum,
                    analyse_qualite__humidite__lt=max_hum
                ).aggregate(avg=Avg('analyse_qualite__humidite'))['avg'] or 0
            
            result.append({
                'humidity_range': label,
                'count': count,
                'total_weight': float(total_weight),
                'avg_humidity': float(avg_humidity)
            })
        
        return result

    @action(detail=False, methods=['post'])
    def export_report(self, request):
        """Exporte un rapport dans le format spécifié."""
        try:
            # Récupérer les paramètres
            export_format = request.data.get('format', 'pdf')  # pdf, excel, csv
            report_data = request.data.get('report_data', {})
            
            if not report_data:
                return Response({
                    'success': False,
                    'message': 'Données du rapport manquantes'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Créer l'exporteur
            exporter = ReportExporter(report_data)
            
            # Exporter selon le format
            if export_format.lower() == 'pdf':
                return exporter.export_pdf()
            elif export_format.lower() in ['excel', 'xlsx']:
                return exporter.export_excel()
            elif export_format.lower() == 'csv':
                return exporter.export_csv()
            else:
                return Response({
                    'success': False,
                    'message': f'Format d\'export non supporté: {export_format}'
                }, status=status.HTTP_400_BAD_REQUEST)
                
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors de l\'export: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
