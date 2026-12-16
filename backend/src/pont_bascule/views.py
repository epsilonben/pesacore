from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db.models import Q

from core.tenant_context import scope_queryset, user_can_access_site
from core.openapi import swagger_fake_queryset
from .models import PontBascule
from .serializers import (
    PontBasculeSerializer,
    PontBasculeCreateSerializer,
    PontBasculeUpdateSerializer,
    PontBasculeDetailSerializer,
    PontBasculeBySiteSerializer,
    PontBasculeListSerializer
)


class PontBasculeViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des ponts bascule"""
    
    permission_classes = [IsAuthenticated]
    queryset = PontBascule.objects.all()
    
    def get_serializer_class(self):
        """Retourne le serialiseur approprie selon l'action"""
        if self.action == 'create':
            return PontBasculeCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return PontBasculeUpdateSerializer
        elif self.action == 'retrieve':
            return PontBasculeDetailSerializer
        elif self.action == 'list':
            return PontBasculeListSerializer
        elif self.action == 'by_site':
            return PontBasculeBySiteSerializer
        return PontBasculeSerializer
    
    def get_queryset(self):
        """Filtre le queryset selon les parametres de requete"""
        queryset = PontBascule.objects.select_related('tenant', 'site')
        fake = swagger_fake_queryset(self, queryset)
        if fake is not None:
            return fake
        queryset = scope_queryset(
            queryset,
            self.request,
        )
        
        # Filtrage par site
        site_id = self.request.query_params.get('site_id')
        if site_id:
            from sitesmgmt.models import Site
            site = Site.objects.filter(id=site_id).first()
            if site is None or not user_can_access_site(self.request.user, site):
                return queryset.none()
            queryset = queryset.filter(site_id=site_id)
        
        # Filtrage par tenant
        tenant_id = self.request.query_params.get('tenant_id')
        if tenant_id:
            queryset = queryset.filter(tenant_id=tenant_id)
        
        # Filtrage par statut
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Filtrage par recherche
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(code__icontains=search) |
                Q(location__icontains=search)
            )
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def by_site(self, request):
        """Recupere les ponts bascule d'un site specifique avec informations completes"""
        site_id = request.query_params.get('site_id')
        if not site_id:
            return Response(
                {'error': 'Le parametre site_id est requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        ponts = self.get_queryset().filter(site_id=site_id)
        serializer = self.get_serializer(ponts, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def reset_api_secret_key(self, request, pk=None):
        """Reinitialise la cle secrete d'API d'un pont bascule"""
        pont_bascule = self.get_object()
        new_key = pont_bascule.reset_api_secret_key()
        
        return Response({
            'message': 'Cle API secrete reinitialisee avec succes',
            'new_key': new_key,
            'warning': 'Cette action invalide toutes les anciennes cles. Les agents devront telecharger une nouvelle configuration.'
        })
    
    @action(detail=True, methods=['post'])
    def set_as_default(self, request, pk=None):
        """Definit un pont bascule comme pont par defaut pour son site"""
        pont_bascule = self.get_object()
        pont_bascule.set_as_default()
        
        return Response({
            'message': f'Le pont {pont_bascule.name} est maintenant le pont par defaut pour le site {pont_bascule.site.name}'
        })
    
    @action(detail=False, methods=['get'])
    def defaults(self, request):
        """Recupere tous les ponts bascule par defaut"""
        ponts = self.get_queryset().filter(is_default=True)
        serializer = self.get_serializer(ponts, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Retourne des statistiques sur les ponts bascule"""
        scoped = self.get_queryset()
        total = scoped.count()
        active = scoped.filter(status='active').count()
        maintenance = scoped.filter(status='maintenance').count()
        inactive = scoped.filter(status='inactive').count()
        defaults = PontBascule.objects.filter(is_default=True).count()
        
        return Response({
            'total': total,
            'active': active,
            'maintenance': maintenance,
            'inactive': inactive,
            'defaults': defaults,
            'status_distribution': {
                'active': active,
                'maintenance': maintenance,
                'inactive': inactive
            }
        })
    
    def perform_create(self, serializer):
        """Sauvegarde le pont bascule avec l'utilisateur createur"""
        serializer.save(created_by=self.request.user)
    
    def perform_update(self, serializer):
        """Sauvegarde le pont bascule avec l'utilisateur modificateur"""
        serializer.save(updated_by=self.request.user)

    @action(detail=True, methods=['post'])
    def process_agent_return(self, request, pk=None):
        """Traite le fichier de retour de l'agent local"""
        pont_bascule = self.get_object()
        
        try:
            # Verifier que les donnees sont presentes
            if not request.data:
                return Response({'error': 'Aucune donnee recue'}, status=status.HTTP_400_BAD_REQUEST)
            
            print(f"🔍 Traitement du retour d'agent pour le pont bascule {pont_bascule.name} (ID: {pont_bascule.id})")
            print(f"📊 Données reçues: {request.data}")
            
            # Valider les donnees avec le serializer
            from .serializers import ScaleAgentReturnSerializer
            serializer = ScaleAgentReturnSerializer(data=request.data)
            if not serializer.is_valid():
                print(f"❌ Validation échouée: {serializer.errors}")
                return Response({
                    'error': 'Donnees invalides',
                    'details': serializer.errors
                }, status=status.HTTP_400_BAD_REQUEST)
            
            print(f"✅ Validation reussie")
            
            # Traiter le retour d'agent
            agent_return = pont_bascule.process_agent_return(request.data)
            
            # Retourner les informations traitees
            from .serializers import PontBasculeAgentReturnSerializer
            return_serializer = PontBasculeAgentReturnSerializer(agent_return)
            
            response_data = {
                'message': 'Retour d\'agent traite avec succes',
                'pont_bascule_updated': return_serializer.data,
                'processed_data': {
                    'version': request.data.get('version'),
                    'installation_completed': request.data.get('metadata', {}).get('installation_completed'),
                    'service_status': request.data.get('serviceInfo', {}).get('status'),
                    'endpoints_count': len(request.data.get('agentEndpoints', {}))
                }
            }
            
            print(f"✅ Traitement termine avec succes")
            print(f"📋 Donnees mises a jour: {return_serializer.data}")
            
            return Response(response_data)
            
        except Exception as e:
            print(f"❌ Erreur lors du traitement: {str(e)}")
            import traceback
            traceback.print_exc()
            return Response({
                'error': f'Erreur lors du traitement du retour d\'agent: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['get'])
    def debug_agent_info(self, request, pk=None):
        """Endpoint de debug pour voir les informations actuelles de l'agent"""
        pont_bascule = self.get_object()
        
        debug_info = {
            'id': pont_bascule.id,
            'name': pont_bascule.name,
            'code': pont_bascule.code,
            'agent_info': {
                'local_ip': pont_bascule.agent_local_ip,
                'mac_address': pont_bascule.agent_mac_address,
                'hostname': pont_bascule.agent_hostname,
                'os_info': pont_bascule.agent_os_info,
                'platform': pont_bascule.agent_platform,
                'version': pont_bascule.agent_version,
                'installation_status': pont_bascule.agent_installation_status,
                'network_status': pont_bascule.agent_network_status,
                'service_name': pont_bascule.agent_service_name,
                'service_status': pont_bascule.agent_service_status,
                'api_key': pont_bascule.agent_api_key[:20] + '...' if pont_bascule.agent_api_key else None,
                'last_communication': pont_bascule.agent_last_communication,
                'health_endpoint': pont_bascule.agent_health_endpoint,
                'weigh_read_endpoint': pont_bascule.agent_weigh_read_endpoint,
                'weigh_stream_endpoint': pont_bascule.agent_weigh_stream_endpoint,
            },
            'network_config': {
                'ws_url': pont_bascule.ws_url,
                'port': pont_bascule.port,
                'network_ip': pont_bascule.network_ip_address,
                'network_subnet': pont_bascule.network_subnet,
                'network_gateway': pont_bascule.network_gateway,
                'network_dns': pont_bascule.network_dns,
            },
            'balance_info': {
                'connected': pont_bascule.agent_balance_connected,
                'model': pont_bascule.agent_balance_model,
                'serial_number': pont_bascule.agent_balance_serial_number,
                'port': pont_bascule.agent_balance_port,
                'baud_rate': pont_bascule.agent_balance_baud_rate,
                'last_calibration': pont_bascule.agent_balance_calibration_date,
                'next_calibration': pont_bascule.agent_balance_next_calibration,
            }
        }
        
        return Response(debug_info)
    
    @action(detail=True, methods=['get'])
    def agent_returns(self, request, pk=None):
        """Retourne l'historique des retours d'agent pour un pont bascule"""
        pont_bascule = self.get_object()
        
        try:
            # Retourner les informations actuelles de l'agent
            from .serializers import PontBasculeAgentReturnSerializer
            serializer = PontBasculeAgentReturnSerializer(pont_bascule)
            
            return Response({
                'pont_bascule': {
                    'id': pont_bascule.id,
                    'name': pont_bascule.name,
                    'code': pont_bascule.code
                },
                'agent_current_status': serializer.data,
                'last_communication': pont_bascule.agent_last_communication,
                'installation_status': pont_bascule.agent_installation_status,
                'service_status': pont_bascule.agent_service_status
            })
            
        except Exception as e:
            return Response({
                'error': f'Erreur lors de la récupération des retours d\'agent: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['get'])
    def latest_agent_return(self, request, pk=None):
        """Retourne le dernier retour d'agent pour un pont bascule"""
        pont_bascule = self.get_object()
        
        try:
            # Retourner les informations actuelles de l'agent
            from .serializers import PontBasculeAgentReturnSerializer
            serializer = PontBasculeAgentReturnSerializer(pont_bascule)
            
            return Response({
                'pont_bascule': {
                    'id': pont_bascule.id,
                    'name': pont_bascule.name,
                    'code': pont_bascule.code
                },
                'agent_status': serializer.data,
                'last_communication': pont_bascule.agent_last_communication,
                'installation_status': pont_bascule.agent_installation_status,
                'service_status': pont_bascule.agent_service_status,
                'endpoints': {
                    'health': pont_bascule.agent_health_endpoint,
                    'weigh_read': pont_bascule.agent_weigh_read_endpoint,
                    'weigh_stream': pont_bascule.agent_weigh_stream_endpoint
                }
            })
                
        except Exception as e:
            return Response({
                'error': f'Erreur lors de la récupération du dernier retour d\'agent: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
