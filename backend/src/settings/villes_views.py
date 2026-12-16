from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import PbSettings
from core.openapi import VillesResponseSerializer
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
import json


@extend_schema_view(
    get_villes=extend_schema(
        parameters=[
            OpenApiParameter('region', str, OpenApiParameter.QUERY),
            OpenApiParameter('type', str, OpenApiParameter.QUERY),
            OpenApiParameter('search', str, OpenApiParameter.QUERY),
        ],
        responses=VillesResponseSerializer,
    ),
    get_regions=extend_schema(responses=VillesResponseSerializer),
    get_villes_stats=extend_schema(responses=VillesResponseSerializer),
)
class VillesViewSet(viewsets.ViewSet):
    """ViewSet pour les villes de la Côte d'Ivoire."""
    permission_classes = [IsAuthenticated]
    serializer_class = VillesResponseSerializer

    @action(detail=False, methods=['get'], url_path='')
    def get_villes(self, request):
        """Récupérer toutes les villes de la Côte d'Ivoire."""
        try:
            setting = PbSettings.get_setting('villes')
            if setting is None:
                return Response({
                    'success': False,
                    'message': 'Aucune ville configurée',
                    'villes': []
                }, status=status.HTTP_404_NOT_FOUND)
            
            # Valider que c'est bien une liste
            if not isinstance(setting, list):
                return Response({
                    'success': False,
                    'message': 'Format de données invalide pour les villes',
                    'villes': []
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            # Appliquer les filtres si présents
            villes = setting.copy()
            region = request.query_params.get('region')
            type_ville = request.query_params.get('type')
            search = request.query_params.get('search')
            
            if region:
                villes = [ville for ville in villes if ville.get('region') == region]
            
            if type_ville:
                villes = [ville for ville in villes if ville.get('type') == type_ville]
            
            if search:
                search_lower = search.lower()
                villes = [ville for ville in villes if 
                         search_lower in ville.get('nom', '').lower() or
                         search_lower in ville.get('region', '').lower()]
            
            # Extraire les régions uniques
            regions = list(set(ville.get('region', '') for ville in setting if ville.get('region')))
            regions.sort()
            
            # Extraire les types uniques
            types = list(set(ville.get('type', '') for ville in setting if ville.get('type')))
            types.sort()
            
            return Response({
                'success': True,
                'message': f'{len(villes)} villes récupérées',
                'villes': villes,
                'total': len(setting),
                'regions': regions,
                'types': types
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors de la récupération des villes: {str(e)}',
                'villes': []
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'], url_path='regions')
    def get_regions(self, request):
        """Récupérer toutes les régions."""
        try:
            setting = PbSettings.get_setting('villes')
            if setting is None or not isinstance(setting, list):
                return Response({
                    'success': False,
                    'message': 'Aucune ville configurée',
                    'regions': []
                }, status=status.HTTP_404_NOT_FOUND)
            
            regions = list(set(ville.get('region', '') for ville in setting if ville.get('region')))
            regions.sort()
            
            return Response({
                'success': True,
                'message': f'{len(regions)} régions récupérées',
                'regions': regions
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors de la récupération des régions: {str(e)}',
                'regions': []
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'], url_path='stats')
    def get_villes_stats(self, request):
        """Récupérer les statistiques des villes."""
        try:
            setting = PbSettings.get_setting('villes')
            if setting is None or not isinstance(setting, list):
                return Response({
                    'success': False,
                    'message': 'Aucune ville configurée',
                    'stats': {}
                }, status=status.HTTP_404_NOT_FOUND)
            
            # Calculer les statistiques
            total = len(setting)
            par_region = {}
            par_type = {}
            
            for ville in setting:
                region = ville.get('region', 'Inconnue')
                type_ville = ville.get('type', 'Inconnu')
                
                par_region[region] = par_region.get(region, 0) + 1
                par_type[type_ville] = par_type.get(type_ville, 0) + 1
            
            return Response({
                'success': True,
                'message': 'Statistiques récupérées',
                'stats': {
                    'total': total,
                    'par_region': par_region,
                    'par_type': par_type
                }
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors du calcul des statistiques: {str(e)}',
                'stats': {}
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
