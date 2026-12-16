"""
Views for weighing app.
"""
import logging
from django.shortcuts import get_object_or_404
from django.db import transaction, models
from django.db.models import Q
from django.utils import timezone
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .permissions import CanModifyWeighing
from django_filters.rest_framework import DjangoFilterBackend
from django_filters import rest_framework as django_filters_module
from core.utils.responses import success_response, error_response
from drf_spectacular.utils import extend_schema
from core.openapi import WorkflowActionResponseSerializer, swagger_fake_queryset
from core.utils.pagination import StandardResultsSetPagination
from core.utils.mixins import TenantScopedMixin
from core.tenant_context import (
    is_platform_operator,
    scope_queryset,
    scope_workflow_queryset,
    user_can_access_site,
)
from .models import (
    WeighingTicket, Camion, Chauffeur, Produit, Fournisseur, 
          Pesee, Ticket, StatutPesee, TypeProduit, 
      RôleAgent, StatutPont, Remorque, Client, Exportateur, 
      Transporteur, Fiche, Conditionnement, WeighingWorkflow, WeighingStep, WeighingAnalysis,
      Magasin, Convoyeur, AnalyseQualite, Email, Refoulement, AutocompleteValue,
      MouvementStock
)
from .serializers import (
    WeighingTicketSerializer, WeighingTicketCreateSerializer, 
    WeighingTicketUpdateSerializer, WeighingTicketListSerializer,
    CamionSerializer, CamionCreateSerializer, CamionUpdateSerializer, ChauffeurSerializer, ProduitSerializer, 
    FournisseurSerializer, PeseeSerializer,
    PeseeCreateSerializer, PeseeUpdateSerializer, PeseeListSerializer,
    TicketSerializer, TicketCreateSerializer, CamionListSerializer,
    ChauffeurListSerializer, ProduitListSerializer, FournisseurListSerializer,
    RemorqueSerializer, RemorqueListSerializer, RemorqueUpdateSerializer, ClientSerializer, ExportateurSerializer,
    TransporteurSerializer, TransporteurListSerializer, FicheSerializer,
    ConditionnementSerializer, ConditionnementListSerializer,
    WeighingWorkflowSerializer, WeighingWorkflowCreateSerializer, WeighingWorkflowUpdateSerializer, WeighingWorkflowListSerializer,
    GrossWeightSaveSerializer, QualityAnalysisSaveSerializer, TareWeightSaveSerializer, WorkflowArchiveSerializer,
          WeighingStepSerializer, WeighingStepCreateSerializer, WeighingAnalysisSerializer, WeighingAnalysisCreateSerializer,
          MagasinSerializer, MagasinListSerializer, ConvoyeurSerializer, ConvoyeurListSerializer,
          AnalyseQualiteSerializer, AnalyseQualiteCreateSerializer,
          EmailSerializer, EmailCreateSerializer, EmailSendSerializer,
          CompleteWeighingSerializer,
          RefoulementSerializer, RefoulementCreateSerializer, RefoulementListSerializer,
          AutocompleteValueSerializer, AutocompleteValueCreateSerializer
)

# Configuration du logger
logger = logging.getLogger(__name__)


class RemorqueViewSet(TenantScopedMixin, viewsets.ModelViewSet):
    """ViewSet pour la gestion des remorques avec filtrage multi-tenant."""
    queryset = Remorque.objects.all()
    serializer_class = RemorqueSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['statut', 'proprietaire']
    search_fields = ['immatriculation', 'marque', 'modele', 'proprietaire']
    ordering_fields = ['immatriculation', 'capacite', 'created_at']
    ordering = ['-created_at']  # Tri par date de création décroissant (plus récent en premier)

    def get_serializer_class(self):
        if self.action == 'list':
            return RemorqueListSerializer
        elif self.action in ['update', 'partial_update']:
            return RemorqueUpdateSerializer
        return RemorqueSerializer

    @action(detail=True, methods=['get'])
    def calculer_volume(self, request, pk=None):
        """Calculer le volume d'une remorque."""
        remorque = self.get_object()
        volume = remorque.calculer_volume()
        immat = remorque.immatriculation if remorque.immatriculation else "sans immatriculation"
        return success_response(
            f"Volume calculé pour la remorque {immat}",
            {'volume': volume}
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return success_response("Remorque creee avec succes.", serializer.data, status.HTTP_201_CREATED, headers=headers)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        if getattr(instance, '_prefetched_objects_cache', None):
            instance._prefetched_objects_cache = {}

        return success_response("Remorque mise a jour avec succes.", serializer.data)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return success_response(message="Remorque supprimee avec succes.")


class ClientViewSet(TenantScopedMixin, viewsets.ModelViewSet):
    """ViewSet pour la gestion des clients avec filtrage multi-tenant."""
    queryset = Client.objects.all()
    serializer_class = ClientSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['type', 'secteur', 'statut']
    search_fields = ['nom', 'type', 'secteur']
    ordering_fields = ['nom', 'type', 'secteur', 'created_at']
    ordering = ['nom']


class ExportateurViewSet(TenantScopedMixin, viewsets.ModelViewSet):
    """ViewSet pour la gestion des exportateurs avec filtrage multi-tenant."""
    queryset = Exportateur.objects.all()
    serializer_class = ExportateurSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['type', 'statut']
    search_fields = ['nom', 'type', 'adresse']
    ordering_fields = ['nom', 'type', 'created_at']
    ordering = ['nom']


class TransporteurViewSet(TenantScopedMixin, viewsets.ModelViewSet):
    """ViewSet pour la gestion des transporteurs avec filtrage multi-tenant."""
    queryset = Transporteur.objects.all()
    serializer_class = TransporteurSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['zone', 'statut']
    search_fields = ['nom', 'zone']
    ordering_fields = ['nom', 'zone', 'created_at']
    ordering = ['nom']

    def get_serializer_class(self):
        if self.action == 'list':
            return TransporteurListSerializer
        return TransporteurSerializer

    def create(self, request, *args, **kwargs):
        """Creer un nouveau transporteur avec reponse formatee."""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            transporteur = serializer.save()
            return success_response(
                "Transporteur cree avec succes",
                serializer.data,
                status.HTTP_201_CREATED
            )
        return error_response(
            "Erreur lors de la creation du transporteur",
            serializer.errors,
            status.HTTP_400_BAD_REQUEST
        )

    def update(self, request, *args, **kwargs):
        """Mettre a jour un transporteur avec reponse formatee."""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        if serializer.is_valid():
            transporteur = serializer.save()
            return success_response(
                "Transporteur mis a jour avec succes",
                serializer.data
            )
        return error_response(
            "Erreur lors de la mise a jour du transporteur",
            serializer.errors,
            status.HTTP_400_BAD_REQUEST
        )

    def destroy(self, request, *args, **kwargs):
        """Supprimer un transporteur avec reponse formatee."""
        instance = self.get_object()
        instance.delete()
        return success_response(
            "Transporteur supprime avec succes",
            status_code=status.HTTP_204_NO_CONTENT
        )


class FicheViewSet(TenantScopedMixin, viewsets.ModelViewSet):
    """ViewSet pour la gestion des fiches de transfert."""
    queryset = Fiche.objects.all()
    serializer_class = FicheSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['type_fichier']
    search_fields = ['numero', 'description']
    ordering_fields = ['numero', 'created_at', 'taille']
    ordering = ['-created_at']

    def get_queryset(self):
        queryset = super().get_queryset()
        fake = swagger_fake_queryset(self, queryset)
        if fake is not None:
            return fake
        if getattr(self.request, 'tenant_context_denied', False):
            return queryset.none()
        user = self.request.user
        if is_platform_operator(user) and getattr(self.request, 'active_tenant', None) is None:
            return queryset
        scoped_pesees = scope_queryset(Pesee.objects.all(), self.request)
        return queryset.filter(
            Q(fiche_pesees__in=scoped_pesees)
            | Q(fiche_pesees__isnull=True)
        ).distinct()

    def perform_create(self, serializer):
        """Sauvegarder la fiche avec la taille du fichier et le contexte tenant."""
        super().perform_create(serializer)
        fiche = serializer.instance
        if fiche.fichier:
            fiche.taille = fiche.fichier.size
            fiche.save(update_fields=['taille'])

    @action(detail=True, methods=['get'])
    def telecharger(self, request, pk=None):
        """Telecharger le fichier de la fiche."""
        fiche = self.get_object()
        # Logique pour le telechargement du fichier
        return success_response(
            f"Fichier de la fiche {fiche.numero} pret pour telechargement",
            {'fichier_url': fiche.fichier.url}
        )


class CamionViewSet(TenantScopedMixin, viewsets.ModelViewSet):
    """ViewSet pour la gestion des camions avec filtrage multi-tenant."""
    queryset = Camion.objects.all()
    serializer_class = CamionSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['marque', 'modele', 'type_vehicule']
    search_fields = ['immatriculation', 'marque', 'modele', 'type_vehicule']
    ordering_fields = ['immatriculation', 'derniere_pesee', 'nombre_passages', 'created_at', 'type_vehicule']
    ordering = ['immatriculation']

    def get_serializer_class(self):
        if self.action == 'list':
            return CamionListSerializer
        elif self.action == 'create':
            return CamionCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return CamionUpdateSerializer
        return CamionSerializer

    def create(self, request, *args, **kwargs):
        """Creer un nouveau camion avec reponse formatee."""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            camion = serializer.save()
            # Utiliser le CamionSerializer pour la reponse pour avoir les bonnes valeurs
            response_serializer = CamionSerializer(camion)
            return success_response(
                "Camion cree avec succes",
                response_serializer.data,
                status.HTTP_201_CREATED
            )
        return error_response(
            "Erreur lors de la creation du camion",
            serializer.errors,
            status.HTTP_400_BAD_REQUEST
        )

    def update(self, request, *args, **kwargs):
        """Mettre a jour un camion avec reponse formatee."""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        if serializer.is_valid():
            camion = serializer.save()
            return success_response(
                "Camion mis a jour avec succes",
                serializer.data
            )
        return error_response(
            "Erreur lors de la mise a jour du camion",
            serializer.errors,
            status.HTTP_400_BAD_REQUEST
        )

    def destroy(self, request, *args, **kwargs):
        """Supprimer un camion avec reponse formatee."""
        instance = self.get_object()
        instance.delete()
        return success_response(
            "Camion supprime avec succes",
            status_code=status.HTTP_204_NO_CONTENT
        )

    @action(detail=True, methods=['post'])
    def calculer_tare_moyenne(self, request, pk=None):
        """Calculer la tare moyenne d'un camion."""
        camion = self.get_object()
        try:
            tare_moyenne = camion.calculer_tare_moyenne()
            return success_response(
                f"Tare moyenne calculée pour le camion {camion.immatriculation}",
                {'tare_moyenne': tare_moyenne}
            )
        except Exception as e:
            return error_response(f"Erreur lors du calcul de la tare moyenne: {str(e)}")

    @action(detail=True, methods=['get'])
    def historique_pesees(self, request, pk=None):
        """Obtenir l'historique des pesees d'un camion."""
        camion = self.get_object()
        pesees = scope_queryset(Pesee.objects.filter(camion=camion), request).order_by('-date_heure')
        serializer = PeseeListSerializer(pesees, many=True)
        return success_response(
            f"Historique des pesees pour le camion {camion.immatriculation}",
            serializer.data
        )


class ChauffeurViewSet(TenantScopedMixin, viewsets.ModelViewSet):
    """ViewSet pour la gestion des chauffeurs avec filtrage multi-tenant."""
    queryset = Chauffeur.objects.prefetch_related('camions').all()
    serializer_class = ChauffeurSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['nombre_livraisons']
    search_fields = ['nom', 'prenom', 'permis']
    ordering_fields = ['nom', 'prenom', 'nombre_livraisons']
    ordering = ['nom', 'prenom']

    def get_serializer_class(self):
        if self.action == 'list':
            return ChauffeurListSerializer
        return ChauffeurSerializer

    @action(detail=True, methods=['get'])
    def historique_livraisons(self, request, pk=None):
        """Obtenir l'historique des livraisons d'un chauffeur."""
        chauffeur = self.get_object()
        pesees = scope_queryset(Pesee.objects.filter(chauffeur=chauffeur), request).order_by('-date_heure')
        serializer = PeseeListSerializer(pesees, many=True)
        return success_response(
            f"Historique des livraisons pour {chauffeur.prenom} {chauffeur.nom}",
            serializer.data
        )


class ProduitViewSet(TenantScopedMixin, viewsets.ModelViewSet):
    """ViewSet pour la gestion des produits avec filtrage multi-tenant."""
    queryset = Produit.objects.all()
    serializer_class = ProduitSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['type', 'qualite_requise', 'categorie', 'conditionnement', 'statut']
    search_fields = ['nom', 'categorie', 'description']
    ordering_fields = ['nom', 'type', 'prix_unitaire', 'poids_moyen']
    ordering = ['nom']

    def get_serializer_class(self):
        if self.action == 'list':
            return ProduitListSerializer
        return ProduitSerializer

    def create(self, request, *args, **kwargs):
        """Creer un nouveau produit."""
        try:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)
            return success_response(
                "Produit cree avec succes",
                serializer.data
            )
        except Exception as e:
            return error_response(f"Erreur lors de la creation: {str(e)}")

    def update(self, request, *args, **kwargs):
        """Mettre a jour un produit."""
        try:
            partial = kwargs.pop('partial', False)
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data, partial=partial)
            serializer.is_valid(raise_exception=True)
            self.perform_update(serializer)
            return success_response(
                "Produit mis a jour avec succes",
                serializer.data
            )
        except Exception as e:
            return error_response(f"Erreur lors de la mise a jour: {str(e)}")

    def destroy(self, request, *args, **kwargs):
        """Supprimer un produit."""
        try:
            instance = self.get_object()
            self.perform_destroy(instance)
            return success_response("Produit supprime avec succes")
        except Exception as e:
            return error_response(f"Erreur lors de la suppression: {str(e)}")

    @action(detail=False, methods=['get'])
    def types_disponibles(self, request):
        """Obtenir la liste des types de produits disponibles."""
        types = [{'value': choice[0], 'display': choice[1]} for choice in TypeProduit.choices]
        return success_response("Types de produits disponibles", types)


class ConditionnementFilter(django_filters_module.FilterSet):
    """FilterSet personnalisé pour les conditionnements avec normalisation du statut."""
    statut = django_filters_module.CharFilter(method='filter_statut')
    type = django_filters_module.CharFilter(field_name='type', lookup_expr='exact')
    unite = django_filters_module.CharFilter(field_name='unite', lookup_expr='exact')
    
    def filter_statut(self, queryset, name, value):
        """Filtrer par statut en acceptant ACTIF/actif et INACTIF/inactif."""
        if value:
            statut_normalized = value.lower()
            if statut_normalized == 'actif':
                return queryset.filter(Q(statut='actif') | Q(statut='ACTIF'))
            elif statut_normalized == 'inactif':
                return queryset.filter(Q(statut='inactif') | Q(statut='INACTIF'))
            else:
                return queryset.filter(statut=value)
        return queryset
    
    class Meta:
        model = Conditionnement
        fields = ['type', 'unite', 'statut']


class ConditionnementViewSet(TenantScopedMixin, viewsets.ModelViewSet):
    """ViewSet pour la gestion des conditionnements avec filtrage multi-tenant."""
    queryset = Conditionnement.objects.all()
    serializer_class = ConditionnementSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = ConditionnementFilter  # Utiliser le FilterSet personnalisé
    search_fields = ['nom', 'dimensions']
    ordering_fields = ['nom', 'type', 'capacite', 'poids_tare']
    ordering = ['nom']
    
    def initial(self, request, *args, **kwargs):
        """Normaliser le paramètre statut avant le filtrage pour éviter les erreurs de validation."""
        # Normaliser statut=ACTIF en statut=actif dans query_params AVANT que DjangoFilterBackend ne le valide
        if hasattr(request, 'query_params') and 'statut' in request.query_params:
            statut = request.query_params.get('statut')
            if statut:
                statut_normalized = statut.lower()
                if statut_normalized in ['actif', 'inactif']:
                    # Modifier directement query_params pour que le FilterSet reçoive la valeur normalisée
                    request.query_params._mutable = True
                    request.query_params['statut'] = statut_normalized
                    request.query_params._mutable = False
        super().initial(request, *args, **kwargs)

    def get_serializer_class(self):
        if self.action == 'list':
            return ConditionnementListSerializer
        return ConditionnementSerializer

    def create(self, request, *args, **kwargs):
        """Creer un nouveau conditionnement."""
        try:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)
            return success_response(
                "Conditionnement cree avec succes",
                serializer.data
            )
        except Exception as e:
            return error_response(f"Erreur lors de la creation: {str(e)}")

    def update(self, request, *args, **kwargs):
        """Mettre a jour un conditionnement."""
        try:
            partial = kwargs.pop('partial', False)
            instance = self.get_object()
            
            # Log des données reçues
            print(f"Données reçues pour conditionnement {instance.id}: {request.data}")
            print(f"Types des données: {[(k, type(v).__name__, v) for k, v in request.data.items()]}")
            
            serializer = self.get_serializer(instance, data=request.data, partial=partial)
            
            if not serializer.is_valid():
                print(f"Erreurs de validation: {serializer.errors}")
                return error_response(
                    "Erreur de validation",
                    serializer.errors,
                    status.HTTP_400_BAD_REQUEST
                )
            
            self.perform_update(serializer)
            return success_response(
                "Conditionnement mis a jour avec succes",
                serializer.data
            )
        except Exception as e:
            print(f"Exception lors de la mise a jour: {str(e)}")
            return error_response(f"Erreur lors de la mise a jour: {str(e)}")

    def destroy(self, request, *args, **kwargs):
        """Supprimer un conditionnement."""
        try:
            instance = self.get_object()
            self.perform_destroy(instance)
            return success_response("Conditionnement supprime avec succes")
        except Exception as e:
            return error_response(f"Erreur lors de la suppression: {str(e)}")


class FournisseurViewSet(TenantScopedMixin, viewsets.ModelViewSet):
    """ViewSet pour la gestion des fournisseurs avec filtrage multi-tenant."""
    queryset = Fournisseur.objects.all()
    serializer_class = FournisseurSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['cooperative']
    search_fields = ['nom', 'cooperative', 'contact']
    ordering_fields = ['nom', 'cooperative']
    ordering = ['nom']

    def get_serializer_class(self):
        if self.action == 'list':
            return FournisseurListSerializer
        return FournisseurSerializer





class PeseeFilter(django_filters_module.FilterSet):
    """FilterSet pour les pesées avec filtres de date, type et provenance."""
    date_from = django_filters_module.DateFilter(field_name='date_heure', lookup_expr='gte')
    date_to = django_filters_module.DateFilter(field_name='date_heure', lookup_expr='lte')
    type_pesee = django_filters_module.CharFilter(field_name='type_pesee', lookup_expr='iexact')
    provenance = django_filters_module.CharFilter(field_name='provenance', lookup_expr='icontains')
    type_vehicule = django_filters_module.CharFilter(
        field_name='camion__type_vehicule',
        lookup_expr='iexact',
    )

    class Meta:
        model = Pesee
        fields = [
            'statut', 'camion', 'remorque', 'chauffeur', 'convoyeur', 'produit',
            'fournisseur', 'client', 'exportateur', 'transporteur', 'magasin',
            'conditionnement', 'pont_bascule', 'type_pesee', 'provenance',
        ]


class PeseeViewSet(TenantScopedMixin, viewsets.ModelViewSet):
    """ViewSet pour la gestion des pesees avec filtrage multi-tenant."""
    queryset = Pesee.objects.all()
    serializer_class = PeseeSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = PeseeFilter
    search_fields = ['reference', 'camion__immatriculation', 'chauffeur__nom', 'chauffeur__prenom']
    ordering_fields = ['date_heure', 'poids_brut', 'statut']
    ordering = ['-date_heure']

    def get_permissions(self):
        """
        Définir les permissions selon l'action.
        """
        if self.action in ['update', 'partial_update']:
            permission_classes = [IsAuthenticated, CanModifyWeighing]
        else:
            permission_classes = [IsAuthenticated]
        
        return [permission() for permission in permission_classes]

    def get_queryset(self):
        """Optimiser les requetes avec les relations selon les parametres."""
        queryset = Pesee.objects.all()
        fake = swagger_fake_queryset(self, queryset)
        if fake is not None:
            return fake
        
        # Verifier si les relations doivent etre incluses
        include_relations = self.request.query_params.get('include_relations', 'false').lower() == 'true'
        expand = self.request.query_params.get('expand', '')
        
        # Precharger les relations necessaires
        select_related_fields = []
        prefetch_related_fields = []
        
        # TOUJOURS inclure analyse_qualite car le serializer l'utilise toujours
        # Cela évite les requêtes N+1 et garantit que chaque pesée récupère sa propre analyse qualité
        select_related_fields.append('analyse_qualite')
        select_related_fields.append('campagne')
        
        if include_relations or expand:
            # Relations directes (select_related)
            if not expand or 'camion' in expand:
                select_related_fields.append('camion')
            if not expand or 'chauffeur' in expand:
                select_related_fields.append('chauffeur')
            if not expand or 'produit' in expand:
                select_related_fields.append('produit')
            if not expand or 'fournisseur' in expand:
                select_related_fields.append('fournisseur')
            if not expand or 'client' in expand:
                select_related_fields.append('client')
            if not expand or 'exportateur' in expand:
                select_related_fields.append('exportateur')
            if not expand or 'transporteur' in expand:
                select_related_fields.append('transporteur')
            if not expand or 'remorque' in expand:
                select_related_fields.append('remorque')
            if not expand or 'agent' in expand:
                select_related_fields.append('agent')
            if not expand or 'pont_bascule' in expand:
                select_related_fields.append('pont_bascule')
            if not expand or 'magasin' in expand:
                select_related_fields.append('magasin')
        
        # Appliquer les optimisations
        if select_related_fields:
            queryset = queryset.select_related(*select_related_fields)
        if prefetch_related_fields:
            queryset = queryset.prefetch_related(*prefetch_related_fields)

        return scope_queryset(queryset, self.request)

    def get_serializer_class(self):
        if self.action == 'create':
            return PeseeCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return PeseeUpdateSerializer
        elif self.action == 'list':
            return PeseeListSerializer
        return PeseeSerializer

    def perform_create(self, serializer):
        """Creer une nouvelle pesee avec l'agent connecte + rattachement lot hybride."""
        extra = {
            'agent': self.request.user,
            'agent_premiere_pesee': self.request.user,
        }
        if getattr(self.request, 'active_tenant', None):
            extra['tenant'] = self.request.active_tenant
        if getattr(self.request, 'active_site', None):
            extra['site'] = self.request.active_site
        pesee = serializer.save(**extra)
        try:
            from weighing.traceability_views import attach_lot_after_pesee_create
            attach_lot_after_pesee_create(pesee, self.request.data, self.request.user)
        except Exception:
            logger.exception('Rattachement lot hybride échoué pour pesée %s', pesee.pk)

    def destroy(self, request, *args, **kwargs):
        """Supprimer une pesée quel que soit son statut, avec ses dépendances."""
        pk = kwargs.get('pk')
        instance = self.get_queryset().filter(pk=pk).first()
        if instance is None:
            return error_response(
                "Pesée introuvable",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        reference = instance.reference
        try:
            with transaction.atomic():
                Ticket.objects.filter(pesee=instance).delete()
                AnalyseQualite.objects.filter(pesee=instance).delete()
                Refoulement.objects.filter(pesee=instance).delete()
                Email.objects.filter(pesee=instance).delete()
                MouvementStock.objects.filter(pesee=instance).delete()
                instance.delete()
        except Exception as exc:
            logger.exception("Erreur suppression pesée %s", reference)
            return error_response(
                f"Impossible de supprimer la pesée {reference}: {exc}",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        return success_response(f"Pesée {reference} supprimée avec succès")

    @action(detail=False, methods=['post'])
    def nouvelle_pesee(self, request):
        """Creer une nouvelle pesee (UC01)."""
        try:
            with transaction.atomic():
                # Valider les donnees
                serializer = PeseeCreateSerializer(data=request.data)
                if not serializer.is_valid():
                    return error_response("Donnees invalides", serializer.errors)

                # Creer la pesee
                pesee = serializer.save(
                    agent=request.user,
                    statut=StatutPesee.EN_ATTENTE_TARE
                )
                try:
                    from weighing.traceability_views import attach_lot_after_pesee_create
                    attach_lot_after_pesee_create(pesee, request.data, request.user)
                except Exception:
                    logger.exception('Rattachement lot hybride échoué pour pesée %s', pesee.pk)

                # Mettre a jour le camion
                camion = pesee.camion
                camion.dernière_pesee = timezone.now()
                camion.nombre_passages += 1
                camion.save()

                # Creer le ticket
                ticket = Ticket.objects.create(
                    reference=f"T{pesee.reference}",
                    format='PDF',
                    pesee=pesee
                )
                ticket.générer_contenu(pesee)

                # Preparer la reponse
                response_data = {
                    'pesee': PeseeCreateSerializer(pesee).data,
                    'ticket': TicketSerializer(ticket).data,
                    'message': 'Pesee creee avec succes'
                }

                return success_response(
                    "Nouvelle pesee creee avec succes",
                    response_data,
                    status=status.HTTP_201_CREATED
                )

        except Exception as e:
            return error_response(f"Erreur lors de la creation de la pesee: {str(e)}")

    @action(detail=True, methods=['post'])
    def marquer_completee(self, request, pk=None):
        """Marquer une pesee comme completee."""
        pesee = self.get_object()
        try:
            print(f"🔍 Tentative de marquage comme complétée - Pesée {pesee.id}:")
            print(f"  - Statut actuel: {pesee.statut}")
            print(f"  - Poids brut: {pesee.poids_brut}")
            print(f"  - Poids tare: {pesee.poids_tare}")
            print(f"  - Agent: {pesee.agent}")
            print(f"  - Agent deuxième pesée: {pesee.agent_deuxieme_pesee}")
            
            # Vérifier que la pesée peut être marquée comme complétée
            if pesee.statut in [StatutPesee.COMPLETEE, StatutPesee.ANNULEE, StatutPesee.REFOULEE]:
                print(f"❌ Pesée déjà finalisée avec le statut: {pesee.statut}")
                return error_response("Cette pesee est deja finalisee (completee, annulee ou refoulee)")
            
            # Vérifier qu'on a au moins le poids brut
            if not pesee.poids_brut:
                print("❌ Poids brut manquant")
                return error_response("Impossible de marquer comme completee: poids brut manquant")

            # Assigner l'agent de la deuxième pesée (tare) si pas défini
            if not pesee.agent_deuxieme_pesee:
                pesee.agent_deuxieme_pesee = request.user
                print(f"✅ Agent deuxième pesée assigné: {request.user}")
            
            # Assigner l'agent principal si pas défini
            if not pesee.agent:
                pesee.agent = request.user
                print(f"✅ Agent principal assigné: {request.user}")

            print("✅ Marquage comme complétée...")
            pesee.marquer_completee()
            pesee.calculer_poids_net()
            print(f"✅ Pesée marquée comme complétée - Nouveau statut: {pesee.statut}")

            return success_response(
                f"Pesee {pesee.reference} marquee comme completee",
                PeseeUpdateSerializer(pesee).data
            )
        except Exception as e:
            print(f"❌ Erreur lors de la finalisation: {str(e)}")
            return error_response(f"Erreur lors de la finalisation: {str(e)}")

    @action(detail=True, methods=['post'])
    def ajouter_observation(self, request, pk=None):
        """Ajouter une observation a une pesee."""
        pesee = self.get_object()
        observation = request.data.get('observation')
        
        if not observation:
            return error_response("L'observation est requise")

        try:
            pesee.ajouter_observation(observation)
            return success_response(
                f"Observation ajoutée à la pesee {pesee.reference}",
                PeseeUpdateSerializer(pesee).data
            )
        except Exception as e:
            return error_response(f"Erreur lors de l'ajout de l'observation: {str(e)}")

    @action(detail=True, methods=['post'])
    def assigner_agent_analyse_qualite(self, request, pk=None):
        """Assigner l'agent d'analyse qualité."""
        pesee = self.get_object()
        try:
            # Assigner l'agent d'analyse qualité
            if not pesee.agent_analyse_qualite:
                pesee.agent_analyse_qualite = request.user
                pesee.save()
            
            return success_response(
                f"Agent d'analyse qualité assigné à la pesee {pesee.reference}",
                PeseeUpdateSerializer(pesee).data
            )
        except Exception as e:
            return error_response(f"Erreur lors de l'assignation de l'agent: {str(e)}")

    @action(detail=True, methods=['post'])
    def refuser_pesee(self, request, pk=None):
        """Refuser une pesee (Alt 4 du cas d'usage)."""
        pesee = self.get_object()
        motif = request.data.get('motif')
        
        if not motif:
            return error_response("Le motif du refus est requis")

        try:
            pesee.statut = StatutPesee.REFOULEE
            pesee.observations = f"REFUSE - Motif: {motif}"
            pesee.save()

            # Creer un ticket de refoulement
            ticket = Ticket.objects.create(
                reference=f"R{pesee.reference}",
                format='PDF',
                pesee=pesee
            )
            ticket.générer_contenu(pesee)

            return success_response(
                f"Pesee {pesee.reference} refusee avec succes",
                {
                    'pesee': PeseeUpdateSerializer(pesee).data,
                    'ticket_refoulement': TicketSerializer(ticket).data
                }
            )
        except Exception as e:
            return error_response(f"Erreur lors du refus de la pesee: {str(e)}")

    @action(detail=False, methods=['get'])
    def en_attente_tare(self, request):
        """Obtenir les pesees en attente de tare avec relations optimisees."""
        # Utiliser le queryset optimise
        queryset = self.get_queryset()
        pesees = queryset.filter(statut=StatutPesee.EN_ATTENTE_TARE)
        serializer = PeseeListSerializer(pesees, many=True)
        return success_response("Pesees en attente de tare", serializer.data)

    @action(detail=False, methods=['get'])
    def en_cours(self, request):
        """Obtenir les pesees en cours (non terminees) avec relations optimisees."""
        # Utiliser le queryset optimise
        queryset = self.get_queryset()
        # Exclure les pesees terminees, annulees ou refoulees
        pesees = queryset.exclude(
            statut__in=[StatutPesee.COMPLETEE, StatutPesee.ANNULEE, StatutPesee.REFOULEE]
        ).order_by('-date_heure')
        serializer = PeseeListSerializer(pesees, many=True)
        return success_response("Pesees en cours", serializer.data)

    @action(detail=False, methods=['get'])
    def tickets(self, request):
        """Obtenir les pesees qui ont abouti a l'emission d'un ticket (COMPLETEE et REFOULEE)."""
        queryset = self.get_queryset()
        
        # Filtrer uniquement les pesees completees et refoulees
        pesees = queryset.filter(
            statut__in=[StatutPesee.COMPLETEE, StatutPesee.REFOULEE]
        ).order_by('-date_heure')
        
        # Appliquer les filtres de recherche et de statut
        search = request.query_params.get('search', '')
        statut_filter = request.query_params.get('statut', '')
        
        if search:
            pesees = pesees.filter(
                Q(reference__icontains=search) |
                Q(camion__immatriculation__icontains=search) |
                Q(chauffeur__nom__icontains=search) |
                Q(chauffeur__prenom__icontains=search)
            )
        
        if statut_filter:
            pesees = pesees.filter(statut=statut_filter)
        
        # Pagination
        page = self.paginate_queryset(pesees)
        if page is not None:
            serializer = PeseeListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = PeseeListSerializer(pesees, many=True)
        return success_response("Tickets de pesee recuperes avec succes", serializer.data)

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """Refuser une pesee avec un motif."""
        pesee = self.get_object()
        motif = request.data.get('motif', '')
        
        if not motif:
            return error_response("Le motif de refus est obligatoire", status.HTTP_400_BAD_REQUEST)
        
        try:
            pesee.statut = StatutPesee.REFOULEE
            pesee.observations = f"{pesee.observations}\n\nRefuse: {motif}" if pesee.observations else f"Refuse: {motif}"
            pesee.save()
            
            return success_response("Pesee refusee avec succes", None)
        except Exception as e:
            return error_response(f"Erreur lors du refus: {str(e)}", status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['post'])
    def add_to_stock(self, request, pk=None):
        """Ajouter une pesee au stock."""
        pesee = self.get_object()
        
        if pesee.statut != StatutPesee.COMPLETEE:
            return error_response("Seules les pesees completees peuvent etre ajoutees au stock", status.HTTP_400_BAD_REQUEST)
        
        if pesee.en_stock:
            return error_response("Cette pesee est deja en stock", status.HTTP_400_BAD_REQUEST)
        
        try:
            pesee.en_stock = True
            pesee.save()
            
            return success_response("Pesee ajoutee au stock avec succes", None)
        except Exception as e:
            return error_response(f"Erreur lors de l'ajout au stock: {str(e)}", status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def statistiques(self, request):
        """Obtenir des statistiques sur les pesees."""
        scoped = self.get_queryset()
        total_pesees = scoped.count()
        pesees_en_cours = scoped.filter(statut=StatutPesee.EN_COURS).count()
        pesees_en_attente = scoped.filter(statut=StatutPesee.EN_ATTENTE_TARE).count()
        pesees_complétées = scoped.filter(statut=StatutPesee.COMPLETEE).count()
        pesees_refoulées = scoped.filter(statut=StatutPesee.REFOULEE).count()

        stats = {
            'total_pesees': total_pesees,
            'pesees_en_cours': pesees_en_cours,
            'pesees_en_attente': pesees_en_attente,
            'pesees_completees': pesees_complétées,
            'pesees_refoulees': pesees_refoulées
        }

        return success_response("Statistiques des pesees", stats)

    @action(detail=False, methods=['post'])
    def complete_weighing(self, request):
        """Achever une pesee et la marquer comme completee."""
        try:
            serializer = CompleteWeighingSerializer(data=request.data)
            if not serializer.is_valid():
                return error_response("Donnees invalides", serializer.errors)

            data = serializer.validated_data
            weighing_id = data['weighing_id']
            
            # Recuperer la pesee
            try:
                pesee = self.get_queryset().get(id=weighing_id)
            except Pesee.DoesNotExist:
                return error_response(f"Pesée avec l'ID {weighing_id} non trouvée")

            # Verifier que la pesee peut etre achevee
            if pesee.statut == StatutPesee.COMPLETEE:
                return error_response("Cette pesée est déjà complétée")
            
            if pesee.statut in [StatutPesee.ANNULEE, StatutPesee.REFOULEE]:
                return error_response("Impossible d'achever une pesée annulée ou refoulée")

            # Verifier que tous les poids sont presents
            if not pesee.poids_brut:
                return error_response("Le poids brut est requis pour achever la pesée")
            
            if not pesee.poids_tare:
                return error_response("Le poids tare est requis pour achever la pesée")

            # Calculer le poids net si necessaire
            if not pesee.poids_net and pesee.poids_brut and pesee.poids_tare:
                pesee.poids_net = pesee.poids_brut - pesee.poids_tare

            # Mettre a jour les observations finales si fournies
            if data.get('final_observations'):
                pesee.observations = data['final_observations']

            # Marquer comme completee
            pesee.statut = StatutPesee.COMPLETEE
            pesee.heure_sortie = timezone.now().time()
            pesee.save(update_fields=['statut', 'heure_sortie', 'observations', 'poids_net'])

            # Log de l'achevement
            logger.info(f"Pesée {pesee.reference} achevée par l'utilisateur {request.user.username}")

            return success_response(
                "Pesée achevée avec succès",
                PeseeUpdateSerializer(pesee).data,
                status=status.HTTP_200_OK
            )

        except Exception as e:
            logger.error(f"Erreur lors de l'achèvement de la pesée: {str(e)}")
            return error_response(f"Erreur lors de l'achèvement: {str(e)}")

    def update(self, request, *args, **kwargs):
        """
        Mettre à jour une pesée avec vérification des permissions.
        Utilise le serializer pour une gestion correcte des ForeignKey.
        """
        logger.info("🚀 MÉTHODE UPDATE APPELÉE - Nouvelle version avec serializer")
        try:
            partial = kwargs.pop('partial', False)
            instance = self.get_object()
            
            # Le système de permissions vérifie déjà les rôles autorisés
            # via la classe CanModifyWeighing dans get_permissions()
            
            # Log pour debug
            logger.info(f"Tentative de modification de pesée {instance.id} (statut: {instance.statut}) par {request.user.username}")
            logger.info(f"Données reçues: {request.data}")
            
            # Utiliser le serializer pour une gestion correcte des ForeignKey
            from .serializers import PeseeUpdateSerializer
            serializer = PeseeUpdateSerializer(
                instance,
                data=request.data,
                partial=partial,
                context={'request': request},
            )
            
            logger.info(f"Serializer utilisé: {serializer.__class__.__name__}")
            logger.info(f"Données du serializer: {serializer.initial_data}")
            
            if serializer.is_valid():
                logger.info("✅ Données validées par le serializer")
                pesee = serializer.save()

                # Mettre à jour / créer l'analyse qualité sans changer le statut de la pesée
                analyse_data = request.data.get('analyse_qualite')
                if isinstance(analyse_data, dict):
                    self._upsert_analyse_qualite(pesee, analyse_data, request.user)

                logger.info(f"✅ Pesée {pesee.reference} mise à jour avec succès")
                
                return success_response(
                    f"Pesée {pesee.reference} mise à jour avec succès",
                    {"id": pesee.id, "reference": pesee.reference}
                )
            else:
                logger.error(f"❌ Erreurs de validation: {serializer.errors}")
                return error_response(
                    "Erreur de validation",
                    serializer.errors,
                    status.HTTP_400_BAD_REQUEST
                )
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la mise à jour de la pesée: {str(e)}")
            return error_response(f"Erreur lors de la mise à jour: {str(e)}")

    def _upsert_analyse_qualite(self, pesee, analyse_data, user):
        """Créer ou mettre à jour l'analyse qualité liée à une pesée (sans changer le statut)."""
        allowed_fields = {
            'grainnage',
            'humidite',
            'quality',
            'quality_level',
            'quality_decision',
            'refraction_sacherie',
            'observations',
            'moisture',
            'proteins',
            'refraction_hum',
            'refraction_qlt',
            'hectoliter_weight',
            'impurities',
            'broken_grains',
            'germinated_grains',
        }
        payload = {
            key: value
            for key, value in analyse_data.items()
            if key in allowed_fields and value is not None and value != ''
        }
        if not payload:
            return None

        analyse = None
        try:
            analyse = pesee.analyse_qualite
        except AnalyseQualite.DoesNotExist:
            analyse = None

        if analyse is None:
            analyse = AnalyseQualite(pesee=pesee, analysed_by=user)

        for key, value in payload.items():
            setattr(analyse, key, value)

        if not analyse.analysed_by:
            analyse.analysed_by = user

        analyse.save()

        if hasattr(analyse, 'calculate_quality_score'):
            try:
                analyse.quality_score = analyse.calculate_quality_score()
                analyse.save(update_fields=['quality_score', 'updated_at'])
            except Exception:
                pass

        return analyse


class TicketViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des tickets."""
    queryset = Ticket.objects.all()
    serializer_class = TicketSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['statut', 'format']
    search_fields = ['reference', 'pesee__reference']
    ordering_fields = ['date_generation', 'statut']
    ordering = ['-date_generation']

    def get_serializer_class(self):
        if self.action == 'create':
            return TicketCreateSerializer
        return TicketSerializer

    def get_queryset(self):
        queryset = Ticket.objects.select_related('pesee')
        fake = swagger_fake_queryset(self, queryset)
        if fake is not None:
            return fake
        scoped_pesees = scope_queryset(Pesee.objects.all(), self.request)
        return queryset.filter(pesee__in=scoped_pesees)

    @action(detail=True, methods=['post'])
    def imprimer(self, request, pk=None):
        """Imprimer un ticket."""
        ticket = self.get_object()
        try:
            if ticket.imprimer():
                return success_response(f"Ticket {ticket.reference} imprime avec succes")
            else:
                return error_response(f"Erreur lors de l'impression du ticket {ticket.reference}")
        except Exception as e:
            return error_response(f"Erreur lors de l'impression: {str(e)}")

    @action(detail=True, methods=['post'])
    def exporter_pdf(self, request, pk=None):
        """Exporter un ticket en PDF."""
        ticket = self.get_object()
        try:
            if ticket.sauvegarder_pdf():
                return success_response(f"Ticket {ticket.reference} exporte en PDF")
            else:
                return error_response(f"Erreur lors de l'export PDF du ticket {ticket.reference}")
        except Exception as e:
            return error_response(f"Erreur lors de l'export PDF: {str(e)}")

    @action(detail=True, methods=['post'])
    def envoyer_email(self, request, pk=None):
        """Envoyer un ticket par email."""
        ticket = self.get_object()
        try:
            if ticket.envoyer_email():
                return success_response(f"Ticket {ticket.reference} envoye par email")
            else:
                return error_response(f"Erreur lors de l'envoi par email du ticket {ticket.référence}")
        except Exception as e:
            return error_response(f"Erreur lors de l'envoi par email: {str(e)}")


# ViewSets existants (gardes pour la compatibilite)
class WeighingTicketViewSet(TenantScopedMixin, viewsets.ModelViewSet):
    """
    ViewSet for WeighingTicket model.
    """
    queryset = WeighingTicket.objects.all()
    tenant_field = None
    site_field = 'site'
    serializer_class = WeighingTicketSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'site', 'created_by']
    search_fields = ['reference', 'product', 'cooperative', 'driver_name', 'truck_plate']
    ordering_fields = ['created_at', 'status', 'brut_weight']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action == 'create':
            return WeighingTicketCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return WeighingTicketUpdateSerializer
        elif self.action == 'list':
            return WeighingTicketListSerializer
        return WeighingTicketSerializer

    def perform_create(self, serializer):
        """
        Create a new weighing ticket with the authenticated user.
        """
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['post'])
    def complete_weighing(self, request, pk=None):
        """
        Complete a weighing ticket by adding tare weight.
        """
        ticket = self.get_object()
        tare_weight = request.data.get('tare_weight')
        
        if not tare_weight:
            return error_response("Le poids tare est requis")
        
        try:
            ticket.tare_weight = tare_weight
            ticket.status = 'COMPLET'
            ticket.save()
            
            return success_response(
                f"Ticket {ticket.reference} complete avec succes",
                WeighingTicketSerializer(ticket).data
            )
        except Exception as e:
            return error_response(f"Erreur lors de la finalisation: {str(e)}")

    @action(detail=True, methods=['post'])
    def reject_weighing(self, request, pk=None):
        """
        Reject a weighing ticket.
        """
        ticket = self.get_object()
        reason = request.data.get('reason')
        
        if not reason:
            return error_response("La raison du refus est requise")
        
        try:
            ticket.status = 'REFOULE'
            ticket.notes = f"REFUSE - Raison: {reason}"
            ticket.save()
            
            return success_response(
                f"Ticket {ticket.reference} refuse avec succes",
                WeighingTicketSerializer(ticket).data
            )
        except Exception as e:
            return error_response(f"Erreur lors du refus: {str(e)}")

    @action(detail=False, methods=['get'])
    def pending_tare(self, request):
        """
        Get weighing tickets pending tare.
        """
        tickets = self.queryset.filter(status='EN_ATTENTE_TARE')
        serializer = WeighingTicketListSerializer(tickets, many=True)
        return success_response("Tickets en attente de tare", serializer.data)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Get weighing statistics.
        """
        total_tickets = WeighingTicket.objects.count()
        pending_tare = WeighingTicket.objects.filter(status='EN_ATTENTE_TARE').count()
        completed = WeighingTicket.objects.filter(status='COMPLET').count()
        rejected = WeighingTicket.objects.filter(status='REFOULE').count()
        
        stats = {
            'total_tickets': total_tickets,
            'pending_tare': pending_tare,
            'completed': completed,
            'rejected': rejected
        }
        
        return success_response("Statistiques des tickets de pesee", stats)


# Nouvelles vues pour le workflow de pesee
class WeighingWorkflowViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des workflows de pesee."""
    queryset = WeighingWorkflow.objects.all()
    serializer_class = WeighingWorkflowSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['workflow_status', 'type_pesee', 'tenant_id', 'site_id']
    search_fields = ['code', 'vehicule', 'produit', 'chauffeur']
    ordering_fields = ['created_at', 'updated_at', 'code']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        """Retourner le serialiseur approprie selon l'action."""
        if self.action == 'create':
            return WeighingWorkflowCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return WeighingWorkflowUpdateSerializer
        elif self.action == 'list':
            return WeighingWorkflowListSerializer
        return WeighingWorkflowSerializer
    
    def get_queryset(self):
        """Filtrer le queryset selon le contexte tenant/site validé."""
        queryset = super().get_queryset()
        fake = swagger_fake_queryset(self, queryset)
        if fake is not None:
            return fake
        queryset = scope_workflow_queryset(queryset, self.request)
        
        # Filtrer par tenant et site si specifies
        tenant_id = self.request.query_params.get('tenant_id')
        site_id = self.request.query_params.get('site_id')
        
        if tenant_id:
            queryset = queryset.filter(tenant_id=tenant_id)
        if site_id:
            queryset = queryset.filter(site_id=site_id)
        
        # Filtrer par statut de workflow
        workflow_status = self.request.query_params.get('workflow_status')
        if workflow_status:
            queryset = queryset.filter(workflow_status=workflow_status)
        
        return queryset
    
    @action(detail=True, methods=['post'])
    def save_gross_weight(self, request, pk=None):
        """Sauvegarder le poids brut (Etape 1)."""
        workflow = self.get_object()
        serializer = GrossWeightSaveSerializer(data=request.data)
        
        if serializer.is_valid():
            weight = serializer.validated_data['weight']
            observations = serializer.validated_data.get('observations', '')
            
            # Mettre a jour le workflow
            workflow.gross_weight = weight
            workflow.workflow_status = 'GROSS_WEIGHT_SAVED'
            workflow.gross_weight_at = timezone.now()
            workflow.gross_weight_user = request.user
            workflow.current_step = 2
            
            if observations:
                workflow.observations = observations
            
            workflow.save()
            
            # Creer ou mettre a jour l'etape
            step, created = WeighingStep.objects.get_or_create(
                workflow=workflow,
                step_number=1,
                defaults={'step_name': 'Pesee brut'}
            )
            step.complete_step(
                step_data={'weight': str(weight), 'observations': observations},
                user=request.user
            )
            
            return success_response(
                "Poids brut enregistre avec succes.",
                {
                    'workflow_id': str(workflow.id),
                    'current_step': workflow.current_step,
                    'can_proceed_to_next': workflow.can_proceed_to_step(2),
                    'gross_weight': str(weight)
                }
            )
        
        return error_response("Donnees invalides.", serializer.errors)
    
    @action(detail=True, methods=['post'])
    def save_quality_analysis(self, request, pk=None):
        """Sauvegarder l'analyse qualite (Etape 2)."""
        workflow = self.get_object()
        serializer = QualityAnalysisSaveSerializer(data=request.data)
        
        if serializer.is_valid():
            # Verifier que l'etape precedente est completee
            if workflow.workflow_status != 'GROSS_WEIGHT_SAVED':
                return error_response(
                    "Impossible de sauvegarder l'analyse qualite. Le poids brut doit d'abord être enregistré."
                )
            
            # Creer ou mettre a jour l'analyse qualite
            analysis_data = serializer.validated_data
            analysis, created = WeighingAnalysis.objects.get_or_create(
                workflow=workflow,
                defaults=analysis_data
            )
            
            if not created:
                for field, value in analysis_data.items():
                    setattr(analysis, field, value)
                analysis.save()
            
            # Calculer le score et le statut
            analysis.calculate_quality_score()
            analysis.determine_quality_status()
            
            # Mettre a jour le workflow
            workflow.workflow_status = 'QUALITY_ANALYSIS_SAVED'
            workflow.quality_analysis_at = timezone.now()
            workflow.quality_analysis_user = request.user
            workflow.current_step = 3
            workflow.save()
            
            # Creer ou mettre a jour l'etape
            step, created = WeighingStep.objects.get_or_create(
                workflow=workflow,
                step_number=2,
                defaults={'step_name': 'Analyse qualite'}
            )
            step.complete_step(
                step_data=analysis_data,
                user=request.user
            )
            
            return success_response(
                "Analyse qualite enregistree avec succes.",
                {
                    'workflow_id': str(workflow.id),
                    'current_step': workflow.current_step,
                    'can_proceed_to_next': workflow.can_proceed_to_step(3),
                    'quality_score': str(analysis.quality_score),
                    'quality_status': analysis.quality_status
                }
            )
        
        return error_response("Donnees invalides.", serializer.errors)
    
    @action(detail=True, methods=['post'])
    def save_tare_weight(self, request, pk=None):
        """Sauvegarder le poids tare (Etape 3)."""
        workflow = self.get_object()
        serializer = TareWeightSaveSerializer(data=request.data)
        
        if serializer.is_valid():
            # Verifier que les etapes precedentes sont completees
            if workflow.workflow_status not in ['GROSS_WEIGHT_SAVED', 'QUALITY_ANALYSIS_SAVED']:
                return error_response(
                    "Impossible de sauvegarder le poids tare. Les etapes precedentes doivent etre completees."
                )
            
            weight = serializer.validated_data['weight']
            observations = serializer.validated_data.get('observations', '')
            
            # Verifier que le poids tare est inferieur au poids brut
            if weight >= workflow.gross_weight:
                return error_response(
                    "Le poids tare doit etre inferieur au poids brut."
                )
            
            # Mettre a jour le workflow
            workflow.tare_weight = weight
            workflow.workflow_status = 'TARE_WEIGHT_SAVED'
            workflow.tare_weight_at = timezone.now()
            workflow.tare_weight_user = request.user
            workflow.current_step = 4
            
            if observations:
                if workflow.observations:
                    workflow.observations += f"\nTare: {observations}"
                else:
                    workflow.observations = f"Tare: {observations}"
            
            workflow.save()
            
            # Creer ou mettre a jour l'etape
            step, created = WeighingStep.objects.get_or_create(
                workflow=workflow,
                step_number=3,
                defaults={'step_name': 'Pesee tare'}
            )
            step.complete_step(
                step_data={'weight': str(weight), 'observations': observations},
                user=request.user
            )
            
            return success_response(
                "Poids tare enregistre avec succes.",
                {
                    'workflow_id': str(workflow.id),
                    'current_step': workflow.current_step,
                    'can_proceed_to_next': workflow.can_proceed_to_step(4),
                    'tare_weight': str(weight),
                    'net_weight': str(workflow.net_weight)
                }
            )
        
        return error_response("Donnees invalides.", serializer.errors)
    
    @action(detail=True, methods=['post'])
    def complete_workflow(self, request, pk=None):
        """Marquer le workflow comme termine (Etape 4)."""
        workflow = self.get_object()
        
        # Verifier que toutes les etapes sont completees
        if workflow.workflow_status != 'TARE_WEIGHT_SAVED':
            return error_response(
                "Impossible de terminer le workflow. Toutes les etapes doivent etre completees."
            )
        
        # Marquer le workflow comme termine
        workflow.workflow_status = 'COMPLETED'
        workflow.current_step = 4
        workflow.save()
        
        # Creer ou mettre a jour l'etape finale
        step, created = WeighingStep.objects.get_or_create(
            workflow=workflow,
            step_number=4,
            defaults={'step_name': 'Ticket final'}
        )
        step.complete_step(
            step_data={'completed_at': timezone.now().isoformat()},
            user=request.user
        )
        
        return success_response(
            "Workflow termine avec succes.",
            {
                'workflow_id': str(workflow.id),
                'current_step': workflow.current_step,
                'workflow_status': workflow.workflow_status,
                'net_weight': str(workflow.net_weight)
            }
        )
    
    @action(detail=True, methods=['post'])
    def archive_workflow(self, request, pk=None):
        """Archiver le workflow."""
        workflow = self.get_object()
        serializer = WorkflowArchiveSerializer(data=request.data)
        
        if serializer.is_valid():
            should_archive = serializer.validated_data['should_archive']
            archive_reason = serializer.validated_data.get('archive_reason', '')
            
            if should_archive:
                workflow.workflow_status = 'ARCHIVED'
                workflow.archived_at = timezone.now()
                workflow.archived_by = request.user
                
                if archive_reason:
                    if workflow.observations:
                        workflow.observations += f"\nArchive: {archive_reason}"
                    else:
                        workflow.observations = f"Archive: {archive_reason}"
                
                workflow.save()
                
                return success_response(
                    "Workflow archive avec succes.",
                    {
                        'workflow_id': str(workflow.id),
                        'workflow_status': workflow.workflow_status,
                        'archived_at': workflow.archived_at.isoformat()
                    }
                )
            else:
                return success_response(
                    "Archivage annule.",
                    {'workflow_id': str(workflow.id)}
                )
        
        return error_response("Donnees invalides.", serializer.errors)
    
    @action(detail=True, methods=['get'])
    def workflow_steps(self, request, pk=None):
        """Obtenir les etapes d'un workflow."""
        workflow = self.get_object()
        steps = workflow.steps.all().order_by('step_number')
        
        return success_response(
            "Etapes du workflow recuperees avec succes.",
            {
                'workflow_id': str(workflow.id),
                'current_step': workflow.current_step,
                'workflow_status': workflow.workflow_status,
                'steps': WeighingStepSerializer(steps, many=True).data
            }
        )
    
    @action(detail=True, methods=['post'])
    def go_to_step(self, request, pk=None):
        """Aller a une etape specifique du workflow."""
        workflow = self.get_object()
        step_number = request.data.get('step_number')
        
        if not step_number or not isinstance(step_number, int) or step_number < 1 or step_number > 4:
            return error_response("Numéro d'étape invalide. Doit être entre 1 et 4.")
        
        # Verifier que l'etape est accessible
        if not workflow.can_proceed_to_step(step_number):
            return error_response(
                f"Impossible d'acceder a l'étape {step_number}. Les étapes précédentes doivent être complétées."
            )
        
        workflow.current_step = step_number
        workflow.save()
        
        return success_response(
            f"Navigation vers l'étape {step_number} réussie.",
            {
                'workflow_id': str(workflow.id),
                'current_step': workflow.current_step,
                'can_proceed_to_next': workflow.can_proceed_to_step(step_number + 1) if step_number < 4 else False
            }
        )
    
    @action(detail=False, methods=['get'])
    def pending_weighings(self, request):
        """Obtenir les pesees en attente."""
        queryset = self.get_queryset().filter(
            workflow_status__in=['DRAFT', 'GROSS_WEIGHT_SAVED', 'QUALITY_ANALYSIS_SAVED']
        )
        
        # Pagination
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = WeighingWorkflowListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = WeighingWorkflowListSerializer(queryset, many=True)
        return success_response(
            "Pesees en attente recuperees avec succes.",
            serializer.data
        )
    
    @action(detail=False, methods=['get'])
    def completed_weighings(self, request):
        """Obtenir les pesees terminees."""
        queryset = self.get_queryset().filter(
            workflow_status__in=['COMPLETED', 'ARCHIVED']
        )
        
        # Pagination
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = WeighingWorkflowListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = WeighingWorkflowListSerializer(queryset, many=True)
        return success_response(
            "Pesees terminees recuperees avec succes.",
            serializer.data
        )


class WeighingAnalysisViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des analyses qualite."""
    queryset = WeighingAnalysis.objects.all()
    serializer_class = WeighingAnalysisSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['quality_status', 'workflow__workflow_status']
    search_fields = ['workflow__code', 'observations']
    ordering_fields = ['created_at', 'quality_score']
    ordering = ['-created_at']

    def get_queryset(self):
        fake = swagger_fake_queryset(self, WeighingAnalysis.objects.all())
        if fake is not None:
            return fake
        scoped_workflows = scope_workflow_queryset(WeighingWorkflow.objects.all(), self.request)
        return WeighingAnalysis.objects.filter(workflow__in=scoped_workflows)
    
    def get_serializer_class(self):
        """Retourner le serialiseur approprie selon l'action."""
        if self.action == 'create':
            return WeighingAnalysisCreateSerializer
        return WeighingAnalysisSerializer


class WeighingStepViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des etapes de pesee."""
    queryset = WeighingStep.objects.all()
    serializer_class = WeighingStepSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'step_number', 'workflow__workflow_status']
    search_fields = ['workflow__code', 'step_name']
    ordering_fields = ['created_at', 'step_number']
    ordering = ['workflow', 'step_number']

    def get_queryset(self):
        fake = swagger_fake_queryset(self, WeighingStep.objects.all())
        if fake is not None:
            return fake
        scoped_workflows = scope_workflow_queryset(WeighingWorkflow.objects.all(), self.request)
        return WeighingStep.objects.filter(workflow__in=scoped_workflows)
    
    def get_serializer_class(self):
        """Retourner le serialiseur approprie selon l'action."""
        if self.action == 'create':
            return WeighingStepCreateSerializer
        return WeighingStepSerializer


# Vues d'API pour les actions specifiques
@extend_schema(request=GrossWeightSaveSerializer, responses={200: WorkflowActionResponseSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def save_gross_weight_api(request, workflow_id):
    """API pour sauvegarder le poids brut."""
    try:
        workflow = scope_workflow_queryset(WeighingWorkflow.objects.all(), request).get(id=workflow_id)
    except WeighingWorkflow.DoesNotExist:
        return error_response("Workflow de pesee non trouve.")
    
    serializer = GrossWeightSaveSerializer(data=request.data)
    if serializer.is_valid():
        weight = serializer.validated_data['weight']
        observations = serializer.validated_data.get('observations', '')
        
        # Mettre a jour le workflow
        workflow.gross_weight = weight
        workflow.workflow_status = 'GROSS_WEIGHT_SAVED'
        workflow.gross_weight_at = timezone.now()
        workflow.gross_weight_user = request.user
        workflow.current_step = 2
        
        if observations:
            workflow.observations = observations
        
        workflow.save()
        
        return success_response(
            "Poids brut enregistre avec succes.",
            {
                'workflow_id': str(workflow.id),
                'current_step': workflow.current_step,
                'can_proceed_to_next': workflow.can_proceed_to_step(2),
                'gross_weight': str(weight)
            }
        )
    
    return error_response("Donnees invalides.", serializer.errors)


@extend_schema(request=QualityAnalysisSaveSerializer, responses={200: WorkflowActionResponseSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def save_quality_analysis_api(request, workflow_id):
    """API pour sauvegarder l'analyse qualite."""
    try:
        workflow = scope_workflow_queryset(WeighingWorkflow.objects.all(), request).get(id=workflow_id)
    except WeighingWorkflow.DoesNotExist:
        return error_response("Workflow de pesee non trouvé.")
    
    serializer = QualityAnalysisSaveSerializer(data=request.data)
    if serializer.is_valid():
        # Verifier que l'etape precedente est completee
        if workflow.workflow_status != 'GROSS_WEIGHT_SAVED':
            return error_response(
                "Impossible de sauvegarder l'analyse qualite. Le poids brut doit d'abord être enregistré."
            )
        
        # Creer ou mettre a jour l'analyse qualite
        analysis_data = serializer.validated_data
        analysis, created = WeighingAnalysis.objects.get_or_create(
            workflow=workflow,
            defaults=analysis_data
        )
        
        if not created:
            for field, value in analysis_data.items():
                setattr(analysis, field, value)
            analysis.save()
        
        # Calculer le score et le statut
        analysis.calculate_quality_score()
        analysis.determine_quality_status()
        
        # Mettre a jour le workflow
        workflow.workflow_status = 'QUALITY_ANALYSIS_SAVED'
        workflow.quality_analysis_at = timezone.now()
        workflow.quality_analysis_user = request.user
        workflow.current_step = 3
        workflow.save()
        
        return success_response(
            "Analyse qualite enregistree avec succes.",
            {
                'workflow_id': str(workflow.id),
                'current_step': workflow.current_step,
                'can_proceed_to_next': workflow.can_proceed_to_step(3),
                'quality_score': str(analysis.quality_score),
                'quality_status': analysis.quality_status
            }
        )
    
    return error_response("Donnees invalides.", serializer.errors)


@extend_schema(request=TareWeightSaveSerializer, responses={200: WorkflowActionResponseSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def save_tare_weight_api(request, workflow_id):
    """API pour sauvegarder le poids tare."""
    try:
        workflow = scope_workflow_queryset(WeighingWorkflow.objects.all(), request).get(id=workflow_id)
    except WeighingWorkflow.DoesNotExist:
        return error_response("Workflow de pesee non trouve.")
    
    serializer = TareWeightSaveSerializer(data=request.data)
    if serializer.is_valid():
        # Verifier que les etapes precedentes sont completees
        if workflow.workflow_status not in ['GROSS_WEIGHT_SAVED', 'QUALITY_ANALYSIS_SAVED']:
            return error_response(
                "Impossible de sauvegarder le poids tare. Les etapes precedentes doivent etre completees."
            )
        
        weight = serializer.validated_data['weight']
        observations = serializer.validated_data.get('observations', '')
        
        # Verifier que le poids tare est inferieur au poids brut
        if weight >= workflow.gross_weight:
            return error_response(
                "Le poids tare doit etre inferieur au poids brut."
            )
        
        # Mettre a jour le workflow
        workflow.tare_weight = weight
        workflow.workflow_status = 'TARE_WEIGHT_SAVED'
        workflow.tare_weight_at = timezone.now()
        workflow.tare_weight_user = request.user
        workflow.current_step = 4
        
        if observations:
            if workflow.observations:
                workflow.observations += f"\nTare: {observations}"
            else:
                workflow.observations = f"Tare: {observations}"
        
        workflow.save()
        
        return success_response(
            "Poids tare enregistre avec succes.",
            {
                'workflow_id': str(workflow.id),
                'current_step': workflow.current_step,
                'can_proceed_to_next': workflow.can_proceed_to_step(4),
                'tare_weight': str(weight),
                'net_weight': str(workflow.net_weight)
            }
        )
    
    return error_response("Donnees invalides.", serializer.errors)


@extend_schema(request=WorkflowArchiveSerializer, responses={200: WorkflowActionResponseSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def archive_workflow_api(request, workflow_id):
    """API pour archiver un workflow."""
    try:
        workflow = scope_workflow_queryset(WeighingWorkflow.objects.all(), request).get(id=workflow_id)
    except WeighingWorkflow.DoesNotExist:
        return error_response("Workflow de pesee non trouve.")
    
    serializer = WorkflowArchiveSerializer(data=request.data)
    if serializer.is_valid():
        should_archive = serializer.validated_data['should_archive']
        archive_reason = serializer.validated_data.get('archive_reason', '')
        
        if should_archive:
            workflow.workflow_status = 'ARCHIVED'
            workflow.archived_at = timezone.now()
            workflow.archived_by = request.user
            
            if archive_reason:
                if workflow.observations:
                    workflow.observations += f"\nArchive: {archive_reason}"
                else:
                    workflow.observations = f"Archive: {archive_reason}"
            
            workflow.save()
            
            return success_response(
                "Workflow archive avec succes.",
                {
                    'workflow_id': str(workflow.id),
                    'workflow_status': workflow.workflow_status,
                    'archived_at': workflow.archived_at.isoformat()
                }
            )
        else:
            return success_response(
                "Archivage annule.",
                {'workflow_id': str(workflow.id)}
            )
    
    return error_response("Donnees invalides.", serializer.errors)


@extend_schema(responses={200: WeighingWorkflowListSerializer(many=True)})
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_pending_weighings_api(request):
    """API pour obtenir les pesees en attente."""
    tenant_id = request.query_params.get('tenant_id')
    site_id = request.query_params.get('site_id')
    
    queryset = scope_workflow_queryset(WeighingWorkflow.objects.all(), request).filter(
        workflow_status__in=['DRAFT', 'GROSS_WEIGHT_SAVED', 'QUALITY_ANALYSIS_SAVED']
    )
    
    if tenant_id:
        queryset = queryset.filter(tenant_id=tenant_id)
    if site_id:
        queryset = queryset.filter(site_id=site_id)
    
    # Pagination
    paginator = StandardResultsSetPagination()
    page = paginator.paginate_queryset(queryset, request)
    
    if page is not None:
        serializer = WeighingWorkflowListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)
    
    serializer = WeighingWorkflowListSerializer(queryset, many=True)
    return success_response(
        "Pesees en attente recuperees avec succes.",
        serializer.data
    )


class MagasinViewSet(TenantScopedMixin, viewsets.ModelViewSet):
    """ViewSet pour la gestion des magasins."""
    queryset = Magasin.objects.all()
    tenant_field = None
    site_field = 'site'
    serializer_class = MagasinSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['type_magasin', 'statut', 'est_operational', 'site']
    search_fields = ['nom', 'code', 'ville', 'region', 'responsable_nom']
    ordering_fields = ['nom', 'code', 'ville', 'created_at']
    ordering = ['nom']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return MagasinListSerializer
        return MagasinSerializer
    
    @action(detail=False, methods=['get'])
    def par_site(self, request):
        """Obtenir les magasins par site."""
        site_id = request.query_params.get('site_id')
        if not site_id:
            return error_response("Le parametre site_id est requis")

        from sitesmgmt.models import Site
        site = Site.objects.filter(id=site_id).first()
        if site is None or not user_can_access_site(request.user, site):
            return error_response("Accès au site refusé", status.HTTP_403_FORBIDDEN)
        
        try:
            magasins = self.get_queryset().filter(site_id=site_id)
            serializer = MagasinListSerializer(magasins, many=True)
            return success_response(f"Magasins du site {site_id}", serializer.data)
        except Exception as e:
            return error_response(f"Erreur lors de la recuperation des magasins: {str(e)}")
    
    @action(detail=False, methods=['get'])
    def par_type(self, request):
        """Obtenir les magasins par type."""
        type_magasin = request.query_params.get('type')
        if not type_magasin:
            return error_response("Le parametre type est requis")
        
        try:
            magasins = self.queryset.filter(type_magasin=type_magasin)
            serializer = MagasinListSerializer(magasins, many=True)
            return success_response(f"Magasins de type {type_magasin}", serializer.data)
        except Exception as e:
            return error_response(f"Erreur lors de la recuperation des magasins: {str(e)}")
    
    @action(detail=True, methods=['get'])
    def produits_acceptes(self, request, pk=None):
        """Obtenir les produits acceptes par un magasin."""
        magasin = self.get_object()
        produits = magasin.produits_acceptes.all()
        serializer = ProduitListSerializer(produits, many=True)
        return success_response(f"Produits acceptes par {magasin.nom}", serializer.data)
    
    @action(detail=True, methods=['post'])
    def ajouter_produit(self, request, pk=None):
        """Ajouter un produit a la liste des produits acceptes."""
        magasin = self.get_object()
        produit_id = request.data.get('produit_id')
        
        if not produit_id:
            return error_response("Le parametre produit_id est requis")
        
        try:
            produit = Produit.objects.get(id=produit_id)
            magasin.produits_acceptes.add(produit)
            return success_response(f"Produit {produit.nom} ajoute au magasin {magasin.nom}")
        except Produit.DoesNotExist:
            return error_response("Produit non trouve")
        except Exception as e:
            return error_response(f"Erreur lors de l'ajout du produit: {str(e)}")
    
    @action(detail=True, methods=['post'])
    def retirer_produit(self, request, pk=None):
        """Retirer un produit de la liste des produits acceptes."""
        magasin = self.get_object()
        produit_id = request.data.get('produit_id')
        
        if not produit_id:
            return error_response("Le parametre produit_id est requis")
        
        try:
            produit = Produit.objects.get(id=produit_id)
            magasin.produits_acceptes.remove(produit)
            return success_response(f"Produit {produit.nom} retire du magasin {magasin.nom}")
        except Produit.DoesNotExist:
            return error_response("Produit non trouve")
        except Exception as e:
            return error_response(f"Erreur lors du retrait du produit: {str(e)}")


class ConvoyeurViewSet(TenantScopedMixin, viewsets.ModelViewSet):
    """ViewSet pour la gestion des convoyeurs."""
    queryset = Convoyeur.objects.all()
    serializer_class = ConvoyeurSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['statut', 'est_autorise', 'type_identification', 'niveau_acces', 'entreprise']
    search_fields = ['nom', 'prenom', 'numero_identification', 'telephone', 'entreprise']
    ordering_fields = ['nom', 'prenom', 'numero_identification', 'created_at']
    ordering = ['nom', 'prenom']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return ConvoyeurListSerializer
        return ConvoyeurSerializer
    
    @action(detail=False, methods=['get'])
    def disponibles(self, request):
        """Obtenir les convoyeurs disponibles."""
        convoyeurs = self.get_queryset().filter(statut='ACTIF', est_autorise=True)
        serializer = ConvoyeurListSerializer(convoyeurs, many=True)
        return success_response("Convoyeurs disponibles", serializer.data)
    
    @action(detail=False, methods=['get'])
    def par_entreprise(self, request):
        """Obtenir les convoyeurs par entreprise."""
        entreprise = request.query_params.get('entreprise')
        if not entreprise:
            return error_response("Le parametre entreprise est requis")
        
        try:
            convoyeurs = self.get_queryset().filter(entreprise__icontains=entreprise)
            serializer = ConvoyeurListSerializer(convoyeurs, many=True)
            return success_response(f"Convoyeurs de l'entreprise {entreprise}", serializer.data)
        except Exception as e:
            return error_response(f"Erreur lors de la récupération des convoyeurs: {str(e)}")
    
    @action(detail=False, methods=['get'])
    def par_camion(self, request):
        """Obtenir les convoyeurs attaches a un camion."""
        camion_id = request.query_params.get('camion_id')
        if not camion_id:
            return error_response("Le parametre camion_id est requis")
        
        try:
            convoyeurs = self.get_queryset().filter(camion_attache_id=camion_id)
            serializer = ConvoyeurListSerializer(convoyeurs, many=True)
            return success_response(f"Convoyeurs du camion {camion_id}", serializer.data)
        except Exception as e:
            return error_response(f"Erreur lors de la recuperation des convoyeurs: {str(e)}")
    
    @action(detail=True, methods=['post'])
    def attacher_camion(self, request, pk=None):
        """Attacher un convoyeur a un camion."""
        convoyeur = self.get_object()
        camion_id = request.data.get('camion_id')
        
        if not camion_id:
            return error_response("Le parametre camion_id est requis")
        
        try:
            camion = Camion.objects.get(id=camion_id)
            convoyeur.camion_attache = camion
            convoyeur.save()
            return success_response(f"Convoyeur {convoyeur.nom_complet_display} attache au camion {camion.immatriculation}")
        except Camion.DoesNotExist:
            return error_response("Camion non trouve")
        except Exception as e:
            return error_response(f"Erreur lors de l'attachement: {str(e)}")
    
    @action(detail=True, methods=['post'])
    def detacher_camion(self, request, pk=None):
        """Detacher un convoyeur de son camion."""
        convoyeur = self.get_object()
        convoyeur.camion_attache = None
        convoyeur.save()
        return success_response(f"Convoyeur {convoyeur.nom_complet_display} detache de son camion")
    
    @action(detail=True, methods=['post'])
    def incrementer_accompagnement(self, request, pk=None):
        """Incrementer le compteur d'accompagnements."""
        convoyeur = self.get_object()
        convoyeur.incrementer_accompagnement()
        return success_response(f"Compteur d'accompagnements incrémenté pour {convoyeur.nom_complet_display}")
    
    @action(detail=True, methods=['get'])
    def historique_accompagnements(self, request, pk=None):
        """Obtenir l'historique des accompagnements d'un convoyeur."""
        convoyeur = self.get_object()
        # Ici on pourrait recuperer l'historique depuis les pesees
        # Pour l'instant, on retourne les informations de base
        data = {
            'convoyeur': ConvoyeurListSerializer(convoyeur).data,
            'nombre_total': convoyeur.nombre_accompagnements,
            'dernier_accompagnement': convoyeur.date_dernier_accompagnement
        }
        return success_response(f"Historique de {convoyeur.nom_complet_display}", data)


class AnalyseQualiteViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des analyses qualite."""
    queryset = AnalyseQualite.objects.select_related('pesee', 'analysed_by').all()
    serializer_class = AnalyseQualiteSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = AnalyseQualite.objects.select_related('pesee', 'analysed_by')
        fake = swagger_fake_queryset(self, queryset)
        if fake is not None:
            return fake
        scoped_pesees = scope_queryset(Pesee.objects.all(), self.request)
        return queryset.filter(pesee__in=scoped_pesees)
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['quality_decision', 'pesee__statut']
    search_fields = ['pesee__reference', 'observations']
    ordering_fields = ['analysed_at', 'quality_score', 'quality_decision']
    ordering = ['-analysed_at']
    
    def get_serializer_class(self):
        """Retourner le bon serializer selon l'action."""
        if self.action == 'create':
            return AnalyseQualiteCreateSerializer
        return AnalyseQualiteSerializer
    
    def create(self, request, *args, **kwargs):
        """Creer une analyse qualite et mettre a jour le statut de la pesee."""
        try:
            with transaction.atomic():
                # VALIDATION: Vérifier qu'au moins un champ significatif est fourni
                data = request.data
                has_valid_data = (
                    (data.get('grainnage') and str(data.get('grainnage', '')).strip() != '') or
                    (data.get('humidite') is not None and data.get('humidite') != 0 and data.get('humidite') != '0') or
                    (data.get('quality') is not None and data.get('quality') != 0 and data.get('quality') != '0') or
                    (data.get('quality_level') and str(data.get('quality_level', '')).strip() != '') or
                    (data.get('quality_decision') and str(data.get('quality_decision', '')).strip() != '')
                )
                
                if not has_valid_data:
                    return error_response(
                        "Impossible de créer une analyse qualité sans données. "
                        "Au moins un des champs suivants doit être rempli: grainnage, humidite, quality, quality_level, quality_decision."
                    )
                
                # Creer l'analyse qualite
                serializer = self.get_serializer(data=request.data)
                serializer.is_valid(raise_exception=True)
                analyse_qualite = serializer.save()
                
                # Mettre a jour le statut de la pesee selon la decision
                pesee = analyse_qualite.pesee
                if analyse_qualite.quality_decision == 'ACCEPTE':
                    pesee.statut = 'EN_ATTENTE_TARE'
                elif analyse_qualite.quality_decision == 'ACCEPTE_RESERVE':
                    pesee.statut = 'EN_ATTENTE_TARE'
                elif analyse_qualite.quality_decision == 'REFUSE':
                    pesee.statut = 'REFOULEE'
                
                pesee.save()
                
                # Retourner la reponse avec l'analyse creee
                response_serializer = AnalyseQualiteSerializer(analyse_qualite)
                return success_response(
                    "Analyse qualite enregistree avec succes",
                    response_serializer.data,
                    status=status.HTTP_201_CREATED
                )
                
        except Exception as e:
            return error_response(f"Erreur lors de l'enregistrement de l'analyse: {str(e)}")
    
    def update(self, request, *args, **kwargs):
        """Mettre a jour une analyse qualite et recalculer le score."""
        try:
            with transaction.atomic():
                instance = self.get_object()
                serializer = self.get_serializer(instance, data=request.data, partial=kwargs.get('partial', False))
                serializer.is_valid(raise_exception=True)
                analyse_qualite = serializer.save()
                
                # Mettre a jour le statut de la pesee si la decision a change
                pesee = analyse_qualite.pesee
                if analyse_qualite.quality_decision == 'ACCEPTE':
                    pesee.statut = 'EN_ATTENTE_TARE'
                elif analyse_qualite.quality_decision == 'ACCEPTE_RESERVE':
                    pesee.statut = 'EN_ATTENTE_TARE'
                elif analyse_qualite.quality_decision == 'REFUSE':
                    pesee.statut = 'REFOULEE'
                
                pesee.save()
                
                return success_response(
                    "Analyse qualite mise a jour avec succes",
                    AnalyseQualiteSerializer(analyse_qualite).data
                )
                
        except Exception as e:
            return error_response(f"Erreur lors de la mise à jour de l'analyse: {str(e)}")
    
    @action(detail=False, methods=['post'])
    def create_for_pesee(self, request):
        """Creer une analyse qualite pour une pesee specifique."""
        pesee_id = request.data.get('pesee_id')
        if not pesee_id:
            return error_response("ID de la pesee requis")
        
        try:
            pesee = scope_queryset(Pesee.objects.all(), request).filter(id=pesee_id).first()
            if pesee is None:
                return error_response("Pesée introuvable", status_code=status.HTTP_404_NOT_FOUND)
            
            # Verifier qu'il n'y a pas deja une analyse pour cette pesee
            if hasattr(pesee, 'analyse_qualite'):
                return error_response("Une analyse qualite existe deja pour cette pesee")
            
            # VALIDATION: Vérifier qu'au moins un champ significatif est fourni
            data = request.data.copy()
            has_valid_data = (
                (data.get('grainnage') and str(data.get('grainnage', '')).strip() != '') or
                (data.get('humidite') is not None and data.get('humidite') != 0 and data.get('humidite') != '0') or
                (data.get('quality') is not None and data.get('quality') != 0 and data.get('quality') != '0') or
                (data.get('quality_level') and str(data.get('quality_level', '')).strip() != '') or
                (data.get('quality_decision') and str(data.get('quality_decision', '')).strip() != '')
            )
            
            if not has_valid_data:
                return error_response(
                    "Impossible de créer une analyse qualité sans données. "
                    "Au moins un des champs suivants doit être rempli: grainnage, humidite, quality, quality_level, quality_decision."
                )
            
            # Creer l'analyse qualite
            data['pesee'] = pesee_id
            
            serializer = AnalyseQualiteCreateSerializer(data=data, context={'request': request})
            serializer.is_valid(raise_exception=True)
            analyse_qualite = serializer.save()
            
            # Mettre a jour le statut de la pesee
            if analyse_qualite.quality_decision == 'ACCEPTE':
                pesee.statut = 'EN_ATTENTE_TARE'
            elif analyse_qualite.quality_decision == 'ACCEPTE_RESERVE':
                pesee.statut = 'EN_ATTENTE_TARE'
            elif analyse_qualite.quality_decision == 'REFUSE':
                pesee.statut = 'REFOULEE'
            
            pesee.save()
            
            return success_response(
                "Analyse qualite creee avec succes",
                AnalyseQualiteSerializer(analyse_qualite).data,
                status=status.HTTP_201_CREATED
            )
            
        except Exception as e:
            return error_response(f"Erreur lors de la création de l'analyse: {str(e)}")


class EmailViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des emails."""
    queryset = Email.objects.all()
    serializer_class = EmailSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Email.objects.all()
        fake = swagger_fake_queryset(self, queryset)
        if fake is not None:
            return fake
        scoped_pesees = scope_queryset(Pesee.objects.all(), self.request)
        return queryset.filter(pesee__in=scoped_pesees)
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['pesee', 'status', 'created_at']
    search_fields = ['subject', 'message', 'recipients']
    ordering_fields = ['created_at', 'sent_at']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action == 'create':
            return EmailCreateSerializer
        return EmailSerializer

    @action(detail=False, methods=['post'])
    def send_email(self, request):
        """Envoyer un email avec piece jointe PDF."""
        try:
            serializer = EmailSendSerializer(data=request.data)
            if not serializer.is_valid():
                return error_response("Donnees invalides", serializer.errors)

            data = serializer.validated_data
            
            # Recuperer la pesee
            pesee = scope_queryset(Pesee.objects.all(), request).filter(id=data['weighing_id']).first()
            if pesee is None:
                return error_response("Pesée introuvable", status_code=status.HTTP_404_NOT_FOUND)
            
            # Creer l'enregistrement email
            email = Email.objects.create(
                pesee=pesee,
                recipients=data['recipients'],
                cc=data.get('cc', []),
                bcc=data.get('bcc', []),
                subject=data['subject'],
                message=data['message'],
                pdf_filename=data['pdf_filename'],
                pdf_content=data['pdf_content'],
                status='PENDING'
            )
            
            # Utiliser le service d'envoi d'email réel
            from .email_service import email_service
            result = email_service.send_weighing_ticket_email({
                'email_id': email.id
            })
            
            if result['success']:
                return success_response(
                    "Email envoyé avec succès",
                    EmailSerializer(email).data,
                    status=status.HTTP_201_CREATED
                )
            else:
                return error_response(f"Erreur lors de l'envoi de l'email: {result['message']}")
            
        except Exception as e:
            return error_response(f"Erreur lors de l'envoi de l'email: {str(e)}")

    @action(detail=True, methods=['post'])
    def resend(self, request, pk=None):
        """Renvoyer un email."""
        try:
            email = self.get_object()
            
            # TODO: Implementer la logique de renvoi
            email.status = 'PENDING'
            email.sent_at = None
            email.error_message = ''
            email.save()
            
            # TODO: Relancer l'envoi
            email.status = 'SENT'
            email.sent_at = timezone.now()
            email.save()
            
            return success_response("Email renvoye avec succes")
            
        except Exception as e:
            return error_response(f"Erreur lors du renvoi: {str(e)}")

    @action(detail=False, methods=['get'])
    def by_weighing(self, request):
        """Recuperer les emails d'une pesee."""
        weighing_id = request.query_params.get('weighing_id')
        if not weighing_id:
            return error_response("weighing_id requis")
        
        try:
            scoped = scope_queryset(Pesee.objects.all(), request).filter(id=weighing_id)
            if not scoped.exists():
                return error_response("Pesée introuvable", status_code=status.HTTP_404_NOT_FOUND)
            emails = Email.objects.filter(pesee_id=weighing_id)
            serializer = EmailSerializer(emails, many=True)
            return success_response("Emails recuperes", serializer.data)
        except Exception as e:
            return error_response(f"Erreur lors de la recuperation: {str(e)}")


class RefoulementViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des refoulements."""
    
    queryset = Refoulement.objects.all()
    serializer_class = RefoulementSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['pesee__reference', 'agent_refoulement', 'date_refoulement']
    search_fields = ['numero_refoulement', 'pesee__reference', 'observations']
    ordering_fields = ['date_refoulement', 'numero_refoulement', 'created_at']
    ordering = ['-date_refoulement']

    def get_serializer_class(self):
        """Retourner le serializer approprié selon l'action."""
        if self.action == 'create':
            return RefoulementCreateSerializer
        elif self.action == 'list':
            return RefoulementListSerializer
        return RefoulementSerializer

    def get_queryset(self):
        """Filtrer les refoulements selon les permissions et le tenant."""
        queryset = super().get_queryset()
        fake = swagger_fake_queryset(self, queryset)
        if fake is not None:
            return fake
        scoped_pesees = scope_queryset(Pesee.objects.all(), self.request)
        queryset = queryset.filter(pesee__in=scoped_pesees)
        
        # Si l'utilisateur est authentifié et n'est pas admin, ne montrer que ses refoulements
        if self.request.user.is_authenticated and not self.request.user.is_staff:
            queryset = queryset.filter(agent_refoulement=self.request.user)
        
        return queryset.select_related('pesee', 'agent_refoulement')

    @action(detail=False, methods=['post'], url_path='creer-refoulement')
    def creer_refoulement(self, request):
        """Créer un refoulement pour une pesée."""
        try:
            pesee_id = request.data.get('pesee')
            if not pesee_id:
                return error_response("ID de la pesée requis")
            
            # Vérifier que la pesée existe et n'est pas déjà refoulée
            pesee = scope_queryset(Pesee.objects.all(), request).filter(id=pesee_id).first()
            if pesee is None:
                return error_response("Pesée introuvable", status_code=status.HTTP_404_NOT_FOUND)
            
            if pesee.statut == StatutPesee.REFOULEE:
                return error_response("Cette pesée est déjà refoulée")
            
            # Créer le refoulement
            serializer = RefoulementCreateSerializer(
                data=request.data,
                context={'request': request}
            )
            
            if serializer.is_valid():
                refoulement = serializer.save()
                response_serializer = RefoulementSerializer(refoulement)
                return success_response(
                    "Refoulement créé avec succès", 
                    response_serializer.data
                )
            else:
                return error_response("Données invalides", serializer.errors)
                
        except Exception as e:
            logger.error(f"Erreur lors de la création du refoulement: {str(e)}")
            return error_response(f"Erreur lors de la création: {str(e)}")

    @action(detail=False, methods=['get'], url_path='motifs-refoulement')
    def get_motifs_refoulement(self, request):
        """Récupérer les motifs de refoulement depuis les paramètres."""
        try:
            from settings.models import PbSettings
            
            setting = PbSettings.get_setting('motif_refoulee')
            if setting is None:
                return error_response("Aucun motif de refoulement configuré")
            
            if not isinstance(setting, list):
                return error_response("Format de données invalide pour les motifs")
            
            return success_response("Motifs récupérés", setting)
            
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des motifs: {str(e)}")
            return error_response(f"Erreur lors de la récupération: {str(e)}")

    @action(detail=True, methods=['get'], url_path='ticket-pdf')
    def get_ticket_pdf(self, request, pk=None):
        """Générer le ticket PDF de refoulement."""
        try:
            refoulement = self.get_object()
            
            # Ici, vous pouvez intégrer la génération PDF
            # Pour l'instant, retourner les données nécessaires
            ticket_data = {
                'refoulement': RefoulementSerializer(refoulement).data,
                'pesee': PeseeSerializer(refoulement.pesee).data,
                'generated_at': timezone.now().isoformat()
            }
            
            return success_response("Données du ticket récupérées", ticket_data)
            
        except Exception as e:
            logger.error(f"Erreur lors de la génération du ticket: {str(e)}")
            return error_response(f"Erreur lors de la génération: {str(e)}")


class AutocompleteValueViewSet(TenantScopedMixin, viewsets.ModelViewSet):
    """ViewSet pour la gestion des valeurs d'autocomplétion."""
    queryset = AutocompleteValue.objects.all()
    serializer_class = AutocompleteValueSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['type', 'tenant', 'site']
    search_fields = ['value']
    ordering_fields = ['-usage_count', '-last_used_at', 'value']
    ordering = ['-usage_count', '-last_used_at', 'value']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return AutocompleteValueCreateSerializer
        return AutocompleteValueSerializer
    
    def get_queryset(self):
        """Filtrer les valeurs selon le tenant et le site actifs."""
        queryset = super().get_queryset()
        fake = swagger_fake_queryset(self, queryset)
        if fake is not None:
            return fake
        
        # Filtrer par type si fourni
        type_filter = self.request.query_params.get('type')
        if type_filter:
            queryset = queryset.filter(type=type_filter)
        
        # Filtrer par tenant et site actifs
        if hasattr(self.request, 'active_tenant') and self.request.active_tenant:
            # Inclure les valeurs globales (tenant=None) et celles du tenant actif
            queryset = queryset.filter(
                Q(tenant=self.request.active_tenant) | Q(tenant__isnull=True)
            )
        
        if hasattr(self.request, 'active_site') and self.request.active_site:
            # Inclure les valeurs globales (site=None) et celles du site actif
            queryset = queryset.filter(
                Q(site=self.request.active_site) | Q(site__isnull=True)
            )
        
        return queryset.distinct()
    
    @action(detail=False, methods=['get'], url_path='by-type')
    def by_type(self, request):
        """Récupérer toutes les valeurs d'un type spécifique pour l'autocomplétion."""
        try:
            type_value = request.query_params.get('type')
            if not type_value:
                return error_response('Le parametre type est requis (provenance ou destination)')
            
            queryset = self.get_queryset().filter(type=type_value)
            
            # Retourner uniquement les valeurs (pour datalist)
            values = queryset.values_list('value', flat=True).distinct()
            
            return success_response(
                f"Valeurs d'autocomplétion pour le type '{type_value}'",
                list(values)
            )
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des valeurs: {str(e)}")
            return error_response(f"Erreur lors de la récupération: {str(e)}")
    
    @action(detail=False, methods=['post'], url_path='create-or-increment')
    def create_or_increment(self, request):
        """Créer une nouvelle valeur ou incrémenter le compteur si elle existe déjà."""
        try:
            type_value = request.data.get('type')
            value = request.data.get('value')
            
            if not type_value or not value:
                return error_response("Les champs 'type' et 'value' sont requis.")
            
            # Normaliser la valeur
            normalized_value = value.strip()
            
            # Chercher une valeur existante (case-insensitive)
            existing = self.get_queryset().filter(
                type=type_value,
                value__iexact=normalized_value
            ).first()
            
            if existing:
                # Incrémenter le compteur
                existing.increment_usage()
                serializer = self.get_serializer(existing)
                return success_response(
                    "Valeur existante mise à jour",
                    serializer.data
                )
            else:
                # Créer une nouvelle valeur
                serializer = AutocompleteValueCreateSerializer(
                    data={
                        'type': type_value,
                        'value': normalized_value
                    },
                    context={'request': request}
                )
                if serializer.is_valid():
                    instance = serializer.save()
                    response_serializer = AutocompleteValueSerializer(instance)
                    return success_response(
                        "Valeur créée avec succès",
                        response_serializer.data,
                        status.HTTP_201_CREATED
                    )
                else:
                    return error_response("Erreur de validation", serializer.errors)
                    
        except Exception as e:
            logger.error(f"Erreur lors de la création/incrémentation: {str(e)}")
            return error_response(f"Erreur lors de la création: {str(e)}")
    
    def perform_create(self, serializer):
        """Créer une valeur avec l'utilisateur actuel."""
        serializer.save(created_by=self.request.user)

