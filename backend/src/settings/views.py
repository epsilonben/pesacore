from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response
from django.http import JsonResponse
from .models import PbSettings
from .serializers import PbSettingsSerializer, MotifRefoulementSerializer
import json


class PbSettingsViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet pour les paramètres de la plateforme."""
    queryset = PbSettings.objects.all()
    serializer_class = PbSettingsSerializer
    lookup_field = 'setting_name'
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'], url_path='motif_refoulee')
    def get_motifs_refoulement(self, request):
        """Récupérer les motifs de refoulement."""
        try:
            setting = PbSettings.get_setting('motif_refoulee')
            if setting is None:
                return Response({
                    'success': False,
                    'message': 'Aucun motif de refoulement configuré',
                    'data': []
                }, status=status.HTTP_404_NOT_FOUND)
            
            # Valider que c'est bien une liste
            if not isinstance(setting, list):
                return Response({
                    'success': False,
                    'message': 'Format de données invalide pour les motifs de refoulement',
                    'data': []
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            return Response({
                'success': True,
                'message': f'{len(setting)} motifs de refoulement récupérés',
                'data': setting
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors de la récupération des motifs: {str(e)}',
                'data': []
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'], url_path='motif_refoulee/categories')
    def get_motifs_by_categorie(self, request):
        """Récupérer les motifs de refoulement groupés par catégorie."""
        try:
            setting = PbSettings.get_setting('motif_refoulee')
            if setting is None or not isinstance(setting, list):
                return Response({
                    'success': False,
                    'message': 'Aucun motif de refoulement configuré',
                    'data': {}
                }, status=status.HTTP_404_NOT_FOUND)
            
            # Grouper par catégorie
            motifs_by_categorie = {}
            for motif in setting:
                categorie = motif.get('categorie', 'Autre')
                if categorie not in motifs_by_categorie:
                    motifs_by_categorie[categorie] = []
                motifs_by_categorie[categorie].append(motif)
            
            return Response({
                'success': True,
                'message': f'Motifs groupés par catégorie',
                'data': motifs_by_categorie
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors du groupement par catégorie: {str(e)}',
                'data': {}
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'], url_path='motif_refoulee/criticite')
    def get_motifs_by_criticite(self, request):
        """Récupérer les motifs de refoulement groupés par criticité."""
        try:
            setting = PbSettings.get_setting('motif_refoulee')
            if setting is None or not isinstance(setting, list):
                return Response({
                    'success': False,
                    'message': 'Aucun motif de refoulement configuré',
                    'data': {}
                }, status=status.HTTP_404_NOT_FOUND)
            
            # Grouper par criticité
            motifs_by_criticite = {}
            for motif in setting:
                criticite = motif.get('criticite', 'Faible')
                if criticite not in motifs_by_criticite:
                    motifs_by_criticite[criticite] = []
                motifs_by_criticite[criticite].append(motif)
            
            return Response({
                'success': True,
                'message': f'Motifs groupés par criticité',
                'data': motifs_by_criticite
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors du groupement par criticité: {str(e)}',
                'data': {}
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'], url_path='motif_refoulee/search')
    def search_motifs(self, request):
        """Rechercher des motifs de refoulement."""
        try:
            query = request.query_params.get('q', '').strip()
            if not query:
                return Response({
                    'success': False,
                    'message': 'Paramètre de recherche manquant',
                    'data': []
                }, status=status.HTTP_400_BAD_REQUEST)
            
            setting = PbSettings.get_setting('motif_refoulee')
            if setting is None or not isinstance(setting, list):
                return Response({
                    'success': False,
                    'message': 'Aucun motif de refoulement configuré',
                    'data': []
                }, status=status.HTTP_404_NOT_FOUND)
            
            # Rechercher dans les motifs
            query_lower = query.lower()
            results = []
            for motif in setting:
                if (query_lower in motif.get('libelle', '').lower() or
                    query_lower in motif.get('description', '').lower() or
                    query_lower in motif.get('categorie', '').lower() or
                    query_lower in motif.get('code', '').lower()):
                    results.append(motif)
            
            return Response({
                'success': True,
                'message': f'{len(results)} motifs trouvés pour "{query}"',
                'data': results
            })
                        
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors de la recherche: {str(e)}',
                'data': []
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'], url_path='liste-villes')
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

    @action(detail=False, methods=['get'], url_path='liste-villes/regions')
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

    @action(detail=False, methods=['get'], url_path='liste-villes/stats')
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