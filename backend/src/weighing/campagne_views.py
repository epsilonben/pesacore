"""
API ViewSet pour la gestion des campagnes agricoles.
"""
import logging

from django.db.models import Q
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend

from core.utils.responses import success_response, error_response
from core.utils.pagination import StandardResultsSetPagination
from core.openapi import swagger_fake_queryset
from sitesmgmt.models import Site, Tenant
from weighing.models import Campagne, TypeEvenementCampagne
from weighing.serializers import (
    CampagneSerializer,
    CampagneListSerializer,
    CampagneCreateSerializer,
    CampagneActionSerializer,
    CampagneNoteSerializer,
)
from weighing.services.campagne_service import (
    CampagneError,
    get_campagne_active,
    planifier,
    ouvrir,
    suspendre,
    cloturer,
    archiver,
    stats_campagne,
    _log_event,
)

logger = logging.getLogger(__name__)


def _is_platform_user(user) -> bool:
    return bool(
        getattr(user, 'is_superuser', False)
        or getattr(user, 'is_staff', False)
    )


class CampagneViewSet(viewsets.ModelViewSet):
    """CRUD + cycle de vie (ouvrir / suspendre / clôturer / archiver)."""

    queryset = Campagne.objects.all()
    serializer_class = CampagneSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['statut', 'tenant', 'tous_les_sites']
    search_fields = ['code', 'nom', 'description']
    ordering_fields = ['date_debut_prevue', 'date_fin_prevue', 'created_at', 'code', 'statut']
    ordering = ['-date_debut_prevue', '-created_at']

    def get_serializer_class(self):
        if self.action == 'list':
            return CampagneListSerializer
        if self.action == 'create':
            return CampagneCreateSerializer
        return CampagneSerializer

    def get_queryset(self):
        qs = Campagne.objects.select_related('created_by', 'tenant').prefetch_related(
            'produits', 'sites', 'evenements', 'evenements__auteur'
        )
        fake = swagger_fake_queryset(self, qs)
        if fake is not None:
            return fake

        # Filtre tenant : contexte actif, ou query param (admins plateforme)
        tenant = getattr(self.request, 'active_tenant', None)
        tenant_param = self.request.query_params.get('tenant')
        if tenant_param and _is_platform_user(self.request.user):
            qs = qs.filter(tenant_id=tenant_param)
        elif tenant:
            qs = qs.filter(tenant=tenant)
        elif not _is_platform_user(self.request.user):
            from core.tenant_context import assigned_tenant_ids
            tenant_ids = assigned_tenant_ids(self.request.user)
            qs = qs.filter(tenant_id__in=tenant_ids) if tenant_ids else qs.none()

        site = getattr(self.request, 'active_site', None)
        scope = self.request.query_params.get('scope', 'current')
        if site and scope != 'all':
            qs = qs.filter(Q(tous_les_sites=True) | Q(sites=site)).distinct()

        statut = self.request.query_params.get('statut')
        if statut:
            qs = qs.filter(statut=statut)

        return qs

    def perform_create(self, serializer):
        request = self.request
        extra = {}

        tenant = serializer.validated_data.get('tenant')
        tenant_id = serializer.validated_data.get('tenant_id')
        if not tenant and tenant_id:
            tenant = Tenant.objects.filter(pk=tenant_id).first()
        if not tenant:
            tenant = getattr(request, 'active_tenant', None)
        if not tenant:
            site = getattr(request, 'active_site', None)
            if site is not None:
                tenant = getattr(site, 'tenant', None)
        if not tenant:
            sites = serializer.validated_data.get('sites') or []
            if sites:
                tenant = getattr(sites[0], 'tenant', None)

        if not tenant:
            from rest_framework.exceptions import ValidationError
            raise ValidationError({
                'tenant_id_write': 'Impossible de déterminer l\'organisation. '
                'Sélectionnez un tenant ou activez un site.'
            })

        extra['tenant'] = tenant
        if self.request.user.is_authenticated:
            extra['created_by'] = self.request.user

        campagne = serializer.save(**extra)
        _log_event(
            campagne,
            TypeEvenementCampagne.CREATION,
            f'Campagne {campagne.code} créée ({campagne.perimetre_label()}).',
            self.request.user,
            {'perimetre': campagne.perimetre_label()},
        )

    def perform_update(self, serializer):
        campagne = serializer.save()
        _log_event(
            campagne,
            TypeEvenementCampagne.MODIFICATION,
            f'Campagne {campagne.code} mise à jour ({campagne.perimetre_label()}).',
            self.request.user,
        )

    def destroy(self, request, *args, **kwargs):
        campagne = self.get_object()
        if campagne.pesees.exists():
            return error_response(
                'Impossible de supprimer une campagne déjà liée à des pesées. '
                'Archivez-la plutôt.',
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        if campagne.est_active:
            return error_response(
                'Clôturez la campagne avant de la supprimer.',
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        return super().destroy(request, *args, **kwargs)

    @action(detail=False, methods=['get'])
    def sites_disponibles(self, request):
        """
        Sites sélectionnables pour une campagne.
        - Entreprise : sites du tenant actif (affectations user, ou tous si admin)
        - Plateforme : passer ?tenant=<id> pour lister les sites de ce tenant
        """
        tenant_id = request.query_params.get('tenant')
        tenant = None
        if tenant_id:
            tenant = Tenant.objects.filter(pk=tenant_id).first()
            if not tenant:
                return error_response('Tenant introuvable')
            if not _is_platform_user(request.user):
                active = getattr(request, 'active_tenant', None)
                if not active or active.id != tenant.id:
                    return error_response(
                        'Accès refusé à ce tenant.',
                        status_code=status.HTTP_403_FORBIDDEN,
                    )
        else:
            tenant = getattr(request, 'active_tenant', None)

        if not tenant:
            return error_response('Tenant requis (contexte actif ou paramètre tenant)')

        # Campagne = périmètre entreprise : tous les sites actifs du tenant
        sites_qs = Site.objects.filter(tenant=tenant, is_active=True).order_by('name')

        data = [
            {
                'id': s.id,
                'code': s.code,
                'name': s.name,
                'tenant_id': s.tenant_id,
            }
            for s in sites_qs
        ]
        return success_response('Sites disponibles', data)

    @action(detail=False, methods=['get'])
    def active(self, request):
        """Campagne courante (ouverte ou suspendue) pour le contexte tenant/site."""
        site = getattr(request, 'active_site', None)
        tenant = getattr(request, 'active_tenant', None)
        tenant_param = request.query_params.get('tenant')
        if tenant_param:
            if _is_platform_user(request.user) or (
                tenant and str(tenant.id) == str(tenant_param)
            ):
                tenant = Tenant.objects.filter(pk=tenant_param).first() or tenant
        if not tenant and site is not None:
            tenant = getattr(site, 'tenant', None)

        campagne = get_campagne_active(tenant, site)
        if not campagne:
            return success_response('Aucune campagne active', None)
        return success_response(
            'Campagne active',
            CampagneSerializer(campagne, context={'request': request}).data,
        )

    @action(detail=True, methods=['post'])
    def planifier(self, request, pk=None):
        campagne = self.get_object()
        try:
            result = planifier(campagne, user=request.user)
        except CampagneError as exc:
            return error_response(str(exc))
        return success_response(
            'Campagne planifiée',
            CampagneSerializer(result, context={'request': request}).data,
        )

    @action(detail=True, methods=['post'])
    def ouvrir(self, request, pk=None):
        serializer = CampagneActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        campagne = self.get_object()
        try:
            result = ouvrir(
                campagne,
                user=request.user,
                forcer=serializer.validated_data.get('forcer', False),
            )
        except CampagneError as exc:
            return error_response(str(exc))
        return success_response(
            'Campagne ouverte',
            CampagneSerializer(result, context={'request': request}).data,
        )

    @action(detail=True, methods=['post'])
    def suspendre(self, request, pk=None):
        serializer = CampagneActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        campagne = self.get_object()
        try:
            result = suspendre(
                campagne,
                user=request.user,
                motif=serializer.validated_data.get('motif', ''),
            )
        except CampagneError as exc:
            return error_response(str(exc))
        return success_response(
            'Campagne suspendue',
            CampagneSerializer(result, context={'request': request}).data,
        )

    @action(detail=True, methods=['post'])
    def cloturer(self, request, pk=None):
        serializer = CampagneActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        campagne = self.get_object()
        try:
            result = cloturer(
                campagne,
                user=request.user,
                motif=data.get('motif', ''),
                forcer=data.get('forcer', False),
            )
        except CampagneError as exc:
            return error_response(str(exc))
        return success_response(
            'Campagne clôturée',
            CampagneSerializer(result, context={'request': request}).data,
        )

    @action(detail=True, methods=['post'])
    def archiver(self, request, pk=None):
        campagne = self.get_object()
        try:
            result = archiver(campagne, user=request.user)
        except CampagneError as exc:
            return error_response(str(exc))
        return success_response(
            'Campagne archivée',
            CampagneSerializer(result, context={'request': request}).data,
        )

    @action(detail=True, methods=['get'])
    def statistiques(self, request, pk=None):
        campagne = self.get_object()
        return success_response('Statistiques campagne', stats_campagne(campagne))

    @action(detail=True, methods=['post'])
    def ajouter_note(self, request, pk=None):
        serializer = CampagneNoteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        campagne = self.get_object()
        event = _log_event(
            campagne,
            TypeEvenementCampagne.NOTE,
            serializer.validated_data['message'],
            request.user,
        )
        from weighing.serializers import CampagneEvenementSerializer
        return success_response(
            'Note ajoutée',
            CampagneEvenementSerializer(event).data,
            status_code=status.HTTP_201_CREATED,
        )
