"""
ViewSets avec système de permissions intégré pour le module weighing.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

from core.utils.pagination import StandardResultsSetPagination
from core.utils.mixins import TenantScopedMixin
from core.utils.responses import success_response, error_response
from .models import (
    Pesee, Produit, Camion, Chauffeur, Fournisseur, 
    WeighingTicket, Ticket, AnalyseQualite, Refoulement
)
from .serializers import (
    PeseeSerializer, ProduitSerializer, CamionSerializer, 
    ChauffeurSerializer, FournisseurSerializer, WeighingTicketSerializer,
    TicketSerializer, AnalyseQualiteSerializer, RefoulementSerializer
)
from .permissions import (
    WeighingPermissionMixin, CanCreateWeighing, CanUpdateWeighing,
    CanCancelWeighing, CanManageProducts, CanManageVehicles,
    CanManageDrivers, CanManageStock, CanGenerateTickets,
    CanManageQualityAnalysis, CanManageRejections
)


class PeseeViewSetWithPermissions(TenantScopedMixin, WeighingPermissionMixin, viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des pesées avec permissions granulaires.
    """
    queryset = Pesee.objects.all()
    serializer_class = PeseeSerializer
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['statut', 'camion', 'chauffeur', 'produit', 'fournisseur', 'pont_bascule']
    search_fields = ['reference', 'camion__immatriculation', 'chauffeur__nom', 'chauffeur__prenom']
    ordering_fields = ['date_heure', 'poids_brut', 'statut']
    ordering = ['-date_heure']

    def get_queryset(self):
        """Optimiser les requêtes avec les relations selon les paramètres."""
        queryset = super().get_queryset()
        
        # Vérifier si les relations doivent être incluses
        include_relations = self.request.query_params.get('include_relations', 'false').lower() == 'true'
        expand = self.request.query_params.get('expand', '')
        
        if include_relations or expand:
            queryset = queryset.select_related(
                'camion', 'chauffeur', 'produit', 'fournisseur', 'pont_bascule'
            ).prefetch_related('tickets')
        
        return queryset

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """
        Annuler une pesée.
        """
        pesee = self.get_object()
        
        # Vérifier les permissions
        if not CanCancelWeighing().check_permission(request, self):
            return error_response("Vous n'avez pas la permission d'annuler cette pesée", status_code=403)
        
        try:
            pesee.statut = StatutPesee.ANNULEE
            pesee.save()
            
            return success_response("Pesée annulée avec succès", {
                'id': pesee.id,
                'reference': pesee.reference,
                'statut': pesee.statut
            })
        except Exception as e:
            return error_response(f"Erreur lors de l'annulation: {str(e)}")

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """
        Approuver une pesée.
        """
        pesee = self.get_object()
        
        # Vérifier les permissions
        if not HasPermission('weighing.approve')().check_permission(request, self):
            return error_response("Vous n'avez pas la permission d'approuver cette pesée", status_code=403)
        
        try:
            pesee.statut = StatutPesee.COMPLETEE
            pesee.save()
            
            return success_response("Pesée approuvée avec succès", {
                'id': pesee.id,
                'reference': pesee.reference,
                'statut': pesee.statut
            })
        except Exception as e:
            return error_response(f"Erreur lors de l'approbation: {str(e)}")

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """
        Rejeter une pesée.
        """
        pesee = self.get_object()
        
        # Vérifier les permissions
        if not HasPermission('weighing.reject')().check_permission(request, self):
            return error_response("Vous n'avez pas la permission de rejeter cette pesée", status_code=403)
        
        try:
            pesee.statut = StatutPesee.REFOULEE
            pesee.save()
            
            return success_response("Pesée rejetée avec succès", {
                'id': pesee.id,
                'reference': pesee.reference,
                'statut': pesee.statut
            })
        except Exception as e:
            return error_response(f"Erreur lors du rejet: {str(e)}")


class ProduitViewSetWithPermissions(TenantScopedMixin, viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des produits avec permissions.
    """
    queryset = Produit.objects.all()
    serializer_class = ProduitSerializer
    permission_classes = [IsAuthenticated, CanManageProducts]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['type_produit', 'is_active']
    search_fields = ['code', 'nom', 'description']
    ordering_fields = ['code', 'nom', 'created_at']
    ordering = ['code']

    def get_queryset(self):
        """Optimiser les requêtes."""
        queryset = super().get_queryset()
        
        # Inclure les relations si nécessaire
        include_relations = self.request.query_params.get('include_relations', 'false').lower() == 'true'
        if include_relations:
            queryset = queryset.select_related('type_produit')
        
        return queryset


class CamionViewSetWithPermissions(TenantScopedMixin, viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des camions avec permissions.
    """
    queryset = Camion.objects.all()
    serializer_class = CamionSerializer
    permission_classes = [IsAuthenticated, CanManageVehicles]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['transporteur', 'is_active']
    search_fields = ['immatriculation', 'marque', 'modele']
    ordering_fields = ['immatriculation', 'marque', 'created_at']
    ordering = ['immatriculation']

    def get_queryset(self):
        """Optimiser les requêtes."""
        queryset = super().get_queryset()
        
        # Inclure les relations si nécessaire
        include_relations = self.request.query_params.get('include_relations', 'false').lower() == 'true'
        if include_relations:
            queryset = queryset.select_related('transporteur')
        
        return queryset


class ChauffeurViewSetWithPermissions(TenantScopedMixin, viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des chauffeurs avec permissions.
    """
    queryset = Chauffeur.objects.all()
    serializer_class = ChauffeurSerializer
    permission_classes = [IsAuthenticated, CanManageDrivers]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['transporteur', 'is_active']
    search_fields = ['nom', 'prenom', 'telephone', 'email']
    ordering_fields = ['nom', 'prenom', 'created_at']
    ordering = ['nom', 'prenom']

    def get_queryset(self):
        """Optimiser les requêtes."""
        queryset = super().get_queryset()
        
        # Inclure les relations si nécessaire
        include_relations = self.request.query_params.get('include_relations', 'false').lower() == 'true'
        if include_relations:
            queryset = queryset.select_related('transporteur')
        
        return queryset


class WeighingTicketViewSetWithPermissions(TenantScopedMixin, viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des tickets de pesée avec permissions.
    """
    queryset = WeighingTicket.objects.all()
    serializer_class = WeighingTicketSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'site', 'created_by']
    search_fields = ['reference', 'product', 'cooperative', 'driver_name', 'truck_plate']
    ordering_fields = ['created_at', 'status', 'brut_weight']
    ordering = ['-created_at']

    def get_permissions(self):
        """
        Définir les permissions selon l'action.
        """
        if self.action == 'list':
            permission_classes = [IsAuthenticated, HasPermission('ticket.read')]
        elif self.action == 'retrieve':
            permission_classes = [IsAuthenticated, HasPermission('ticket.read')]
        elif self.action == 'create':
            permission_classes = [IsAuthenticated, HasPermission('ticket.create')]
        elif self.action == 'update':
            permission_classes = [IsAuthenticated, HasPermission('ticket.update')]
        elif self.action == 'partial_update':
            permission_classes = [IsAuthenticated, HasPermission('ticket.update')]
        elif self.action == 'destroy':
            permission_classes = [IsAuthenticated, HasPermission('ticket.delete')]
        elif self.action == 'generate':
            permission_classes = [IsAuthenticated, CanGenerateTickets]
        elif self.action == 'print':
            permission_classes = [IsAuthenticated, CanGenerateTickets]
        else:
            permission_classes = [IsAuthenticated]
        
        return [permission() for permission in permission_classes]

    @action(detail=True, methods=['post'])
    def generate(self, request, pk=None):
        """
        Générer un ticket de pesée.
        """
        ticket = self.get_object()
        
        try:
            # Logique de génération du ticket
            # (à implémenter selon les besoins métier)
            
            return success_response("Ticket généré avec succès", {
                'id': ticket.id,
                'reference': ticket.reference,
                'status': ticket.status
            })
        except Exception as e:
            return error_response(f"Erreur lors de la génération: {str(e)}")

    @action(detail=True, methods=['post'])
    def print(self, request, pk=None):
        """
        Imprimer un ticket de pesée.
        """
        ticket = self.get_object()
        
        try:
            # Logique d'impression du ticket
            # (à implémenter selon les besoins métier)
            
            return success_response("Ticket imprimé avec succès", {
                'id': ticket.id,
                'reference': ticket.reference
            })
        except Exception as e:
            return error_response(f"Erreur lors de l'impression: {str(e)}")


class AnalyseQualiteViewSetWithPermissions(TenantScopedMixin, viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des analyses qualité avec permissions.
    """
    queryset = AnalyseQualite.objects.all()
    serializer_class = AnalyseQualiteSerializer
    permission_classes = [IsAuthenticated, CanManageQualityAnalysis]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['pesee', 'statut', 'is_active']
    search_fields = ['reference', 'pesee__reference']
    ordering_fields = ['created_at', 'statut']
    ordering = ['-created_at']

    def get_queryset(self):
        """Optimiser les requêtes."""
        queryset = super().get_queryset()
        
        # Inclure les relations si nécessaire
        include_relations = self.request.query_params.get('include_relations', 'false').lower() == 'true'
        if include_relations:
            queryset = queryset.select_related('pesee', 'pesee__produit')
        
        return queryset


class RefoulementViewSetWithPermissions(TenantScopedMixin, viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des refoulements avec permissions.
    """
    queryset = Refoulement.objects.all()
    serializer_class = RefoulementSerializer
    permission_classes = [IsAuthenticated, CanManageRejections]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['pesee', 'motif', 'is_active']
    search_fields = ['reference', 'pesee__reference', 'motif']
    ordering_fields = ['created_at', 'motif']
    ordering = ['-created_at']

    def get_queryset(self):
        """Optimiser les requêtes."""
        queryset = super().get_queryset()
        
        # Inclure les relations si nécessaire
        include_relations = self.request.query_params.get('include_relations', 'false').lower() == 'true'
        if include_relations:
            queryset = queryset.select_related('pesee', 'pesee__produit')
        
        return queryset
