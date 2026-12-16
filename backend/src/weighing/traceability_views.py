"""API ViewSets traçabilité : lots, parcours, stocks lot, transferts, commerce."""
from __future__ import annotations

import logging
from decimal import Decimal

from django.db.models import Sum
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django_filters.rest_framework import DjangoFilterBackend

from core.utils.responses import success_response, error_response
from core.utils.pagination import StandardResultsSetPagination
from core.openapi import swagger_fake_queryset, TraceabilityDashboardSerializer
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from weighing.models import (
    Client,
    CodeSequenceConfig,
    Fournisseur,
    Invoice,
    Lot,
    LotPathRun,
    LotPathStepRun,
    Magasin,
    MagasinTransfer,
    Pesee,
    Produit,
    SalesDossier,
    SalesPathStepRun,
    StockLotMagasin,
    TariffConfig,
    TraceabilityDocument,
    WeighingPathDefinition,
    WeighingPathStepDef,
    WeighingPathVersion,
)
from weighing.traceability_serializers import (
    CodeSequenceConfigSerializer,
    CompleteStepSerializer,
    InvoiceSerializer,
    LotCreateSerializer,
    LotListSerializer,
    LotPathRunSerializer,
    LotSerializer,
    MagasinTransferSerializer,
    MiseEnMagasinSerializer,
    PathCreateSerializer,
    SalesDossierCreateSerializer,
    SalesDossierSerializer,
    SalesLineCreateSerializer,
    StockLotMagasinSerializer,
    TariffConfigSerializer,
    TraceabilityDocumentSerializer,
    TransferCreateSerializer,
    VersionStepsSerializer,
    WeighingPathDefinitionSerializer,
    WeighingPathVersionSerializer,
)
from weighing.services.lot_service import (
    LotError,
    create_lot,
    ensure_lot_for_pesee,
)
from weighing.services.path_service import (
    PathError,
    complete_step,
    create_path_with_first_version,
    publish_version,
    start_path_run,
)
from weighing.services.stock_lot_service import StockLotError, mise_en_magasin
from weighing.services.transfer_service import (
    TransferError,
    annuler_transfer,
    create_transfer,
    expedier_transfer,
    receptionner_transfer,
    valider_transfer,
)
from weighing.services.sales_service import (
    SalesError,
    add_line,
    annuler_dossier,
    complete_sales_step,
    confirmer_dossier,
    create_dossier,
    valider_dossier,
)
from weighing.platform_utils import is_platform_user as _is_platform_user

logger = logging.getLogger(__name__)


def _resolve_write_tenant_site(request, *, tenant_id=None, site_id=None, site_required=False):
    """
    Résout tenant/site pour une écriture :
    - utilisateur entreprise : contexte actif / affectation ;
    - admin plateforme : tenant_id (et site_id) explicites dans le corps.
    """
    tenant, site = _tenant_site(request)
    error = None

    if tenant_id is not None:
        if not _is_platform_user(request.user):
            error = 'Organisation non modifiable pour ce profil'
        else:
            from sitesmgmt.models import Tenant

            tenant = Tenant.objects.filter(pk=tenant_id, is_active=True).first()
            if not tenant:
                error = 'Organisation introuvable'

    if site_id is not None and not error:
        from sitesmgmt.models import Site

        site_obj = Site.objects.filter(pk=site_id, is_active=True).first()
        if not site_obj:
            error = 'Site introuvable'
        elif tenant and site_obj.tenant_id != tenant.id:
            error = 'Site incompatible avec l\'organisation'
        else:
            tenant = tenant or site_obj.tenant
            site = site_obj

    if not tenant:
        error = error or 'Tenant requis'
    if site_required and not site:
        error = error or 'Site requis'

    return tenant, site, error


def _tenant_site(request):
    """Tenant/site actifs (headers middleware) avec repli sur l'affectation utilisateur."""
    tenant = getattr(request, 'active_tenant', None)
    site = getattr(request, 'active_site', None)
    if not tenant and site is not None:
        tenant = getattr(site, 'tenant', None)
    if getattr(request, 'tenant_context_denied', False) and not _is_platform_user(getattr(request, 'user', None)):
        return None, None
    if (not tenant or not site) and getattr(request, 'user', None) and request.user.is_authenticated:
        from sitesmgmt.models import UserSiteAssignment

        assignment = (
            UserSiteAssignment.objects.filter(user=request.user, is_active=True)
            .select_related('site', 'site__tenant')
            .order_by('-is_default', 'id')
            .first()
        )
        if assignment:
            site = site or assignment.site
            tenant = tenant or getattr(assignment.site, 'tenant', None)
    return tenant, site


def _fail_closed_qs(qs, request, tenant_lookup='tenant', site_lookup='site', apply_site=True):
    tenant, site = _tenant_site(request)
    if tenant:
        qs = qs.filter(**{tenant_lookup: tenant})
    elif not _is_platform_user(getattr(request, 'user', None)):
        return qs.none()
    if apply_site and site and request.query_params.get('scope') != 'all' and site_lookup:
        qs = qs.filter(**{site_lookup: site})
    return qs


class LotViewSet(viewsets.ModelViewSet):
    queryset = Lot.objects.all()
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['statut', 'produit', 'site', 'fournisseur']
    search_fields = ['code', 'provenance', 'notes']
    ordering_fields = ['created_at', 'code', 'statut']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action == 'list':
            return LotListSerializer
        if self.action == 'create':
            return LotCreateSerializer
        return LotSerializer

    def get_queryset(self):
        qs = Lot.objects.select_related(
            'produit', 'fournisseur', 'site', 'tenant', 'created_by'
        ).prefetch_related(
            'events',
            'stocks_magasin',
            'stocks_magasin__magasin',
            'documents',
            'path_runs',
            'path_runs__path_version',
            'path_runs__path_version__path',
            'path_runs__step_runs',
            'path_runs__step_runs__step_def',
            'path_runs__step_runs__step_def__fields',
        )
        fake = swagger_fake_queryset(self, qs)
        if fake is not None:
            return fake
        tenant, site = _tenant_site(self.request)
        if tenant:
            qs = qs.filter(tenant=tenant)
        elif not (self.request.user.is_staff or self.request.user.is_superuser):
            return qs.none()
        if site and self.request.query_params.get('scope') != 'all':
            qs = qs.filter(site=site)
        return qs

    def create(self, request, *args, **kwargs):
        ser = LotCreateSerializer(data=request.data)
        if not ser.is_valid():
            return error_response('Données invalides', ser.errors)
        data = ser.validated_data
        tenant, site, scope_err = _resolve_write_tenant_site(
            request,
            tenant_id=data.get('tenant_id') if _is_platform_user(request.user) else None,
            site_id=data.get('site_id') if _is_platform_user(request.user) else None,
            site_required=True,
        )
        if scope_err:
            return error_response(scope_err, status_code=status.HTTP_400_BAD_REQUEST)
        try:
            ouverture = data.get('ouverture') or {}
            notes = data.get('notes') or ''
            if ouverture:
                import json
                notes = (notes + '\n' if notes else '') + json.dumps(ouverture, ensure_ascii=False)
            path_id = data.get('path_id')
            path = WeighingPathDefinition.objects.filter(pk=path_id).first() if path_id else None
            type_op = data.get('type_operation') or (
                path.type_operation if path else 'RECEPTION'
            )
            lot = create_lot(
                tenant=tenant,
                site=site,
                produit=Produit.objects.filter(pk=data.get('produit_id')).first() if data.get('produit_id') else None,
                fournisseur=Fournisseur.objects.filter(pk=data.get('fournisseur_id')).first() if data.get('fournisseur_id') else None,
                provenance=data.get('provenance', ''),
                notes=notes,
                quantite_initiale_kg=data.get('quantite_initiale_kg'),
                code=data.get('code') or None,
                user=request.user,
                type_operation=type_op,
            )
            if path:
                start_path_run(lot=lot, path_definition=path, user=request.user)
            return success_response(
                'Lot créé',
                LotSerializer(lot).data,
                status_code=status.HTTP_201_CREATED,
            )
        except (LotError, PathError) as e:
            return error_response(str(e))

    @action(detail=True, methods=['post'], url_path='start-path')
    def start_path(self, request, pk=None):
        lot = self.get_object()
        path_id = request.data.get('path_id')
        version_id = request.data.get('path_version_id')
        extra_ids = request.data.get('lot_ids') or []
        try:
            lots = [lot]
            if isinstance(extra_ids, list) and extra_ids:
                # Conserver l’ordre : lot courant en tête s’il est dans la liste, sinon prepend
                ordered_ids = [str(x) for x in extra_ids]
                if str(lot.id) in ordered_ids:
                    ordered_ids = [str(lot.id)] + [i for i in ordered_ids if i != str(lot.id)]
                else:
                    ordered_ids = [str(lot.id)] + ordered_ids
                found = {
                    str(l.id): l
                    for l in Lot.objects.filter(id__in=ordered_ids)
                }
                lots = [found[i] for i in ordered_ids if i in found]
                if not lots:
                    lots = [lot]
            kwargs = {'lots': lots, 'user': request.user}
            if version_id:
                kwargs['path_version'] = WeighingPathVersion.objects.get(pk=version_id)
            elif path_id:
                kwargs['path_definition'] = WeighingPathDefinition.objects.get(pk=path_id)
            else:
                return error_response('path_id ou path_version_id requis')
            run = start_path_run(**kwargs)
            return success_response('Parcours démarré', LotPathRunSerializer(run).data)
        except Exception as e:
            return error_response(str(e))

    @action(detail=True, methods=['post'], url_path='mise-en-magasin')
    def mise_en_magasin_action(self, request, pk=None):
        lot = self.get_object()
        ser = MiseEnMagasinSerializer(data=request.data)
        if not ser.is_valid():
            return error_response('Données invalides', ser.errors)
        try:
            mouvements = mise_en_magasin(
                lot,
                ser.validated_data['repartition'],
                user=request.user,
                observations=ser.validated_data.get('observations', ''),
            )
            return success_response(
                'Mise en magasin effectuée',
                {
                    'lot': LotSerializer(lot).data,
                    'mouvements': [m.reference for m in mouvements],
                },
            )
        except StockLotError as e:
            return error_response(str(e))

    @action(detail=False, methods=['get'])
    def searchable(self, request):
        """Liste légère pour sélecteur hybride Nouvelle pesée."""
        qs = self.get_queryset().exclude(statut='ANNULE')[:50]
        q = request.query_params.get('q')
        if q:
            qs = self.get_queryset().filter(code__icontains=q).exclude(statut='ANNULE')[:50]
        return success_response('OK', LotListSerializer(qs, many=True).data)


class WeighingPathViewSet(viewsets.ModelViewSet):
    queryset = WeighingPathDefinition.objects.all().order_by('-created_at')
    serializer_class = WeighingPathDefinitionSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    search_fields = ['code', 'nom']
    filterset_fields = ['is_active']
    ordering = ['-created_at']

    def get_queryset(self):
        qs = WeighingPathDefinition.objects.prefetch_related(
            'versions', 'versions__steps', 'versions__steps__fields'
        )
        fake = swagger_fake_queryset(self, qs)
        if fake is not None:
            return fake
        tenant, _ = _tenant_site(self.request)
        tenant_param = self.request.query_params.get('tenant')
        if tenant_param and _is_platform_user(self.request.user):
            qs = qs.filter(tenant_id=tenant_param)
        elif tenant:
            qs = qs.filter(tenant=tenant)
        elif not _is_platform_user(self.request.user):
            return qs.none()
        site_param = self.request.query_params.get('site')
        if site_param:
            qs = qs.filter(site_id=site_param)
        return qs

    def create(self, request, *args, **kwargs):
        ser = PathCreateSerializer(data=request.data)
        if not ser.is_valid():
            return error_response('Données invalides', ser.errors)
        data = ser.validated_data
        tenant, site_obj, scope_err = _resolve_write_tenant_site(
            request,
            tenant_id=data.get('tenant_id'),
            site_id=data.get('site_id'),
            site_required=False,
        )
        if scope_err:
            return error_response(scope_err, status_code=status.HTTP_400_BAD_REQUEST)
        try:
            path = create_path_with_first_version(
                tenant=tenant,
                code=data.get('code') or None,
                nom=data['nom'],
                description=data.get('description', ''),
                site=site_obj,
                steps=data.get('steps') or [],
                type_operation=data.get('type_operation') or 'RECEPTION',
            )
            return success_response(
                'Parcours créé',
                WeighingPathDefinitionSerializer(path).data,
                status_code=status.HTTP_201_CREATED,
            )
        except Exception as e:
            return error_response(str(e))

    @action(detail=True, methods=['post'], url_path='add-version')
    def add_version(self, request, pk=None):
        path = self.get_object()
        ser = VersionStepsSerializer(data=request.data)
        if not ser.is_valid():
            return error_response('Données invalides', ser.errors)
        last = path.versions.order_by('-version_number').first()
        n = (last.version_number if last else 0) + 1
        version = WeighingPathVersion.objects.create(path=path, version_number=n)
        from weighing.services.path_service import _create_step_fields
        for i, step in enumerate(ser.validated_data['steps'], start=1):
            step_obj = WeighingPathStepDef.objects.create(
                version=version,
                ordre=step.get('ordre', i),
                code=step['code'],
                nom=step['nom'],
                comportement=step.get('comportement', 'SUIVI'),
                obligatoire=step.get('obligatoire', True),
            )
            _create_step_fields(step_obj, step.get('fields') or [])
        return success_response('Version créée', WeighingPathVersionSerializer(version).data)

    @extend_schema(
        parameters=[
            OpenApiParameter('version_id', OpenApiTypes.UUID, OpenApiParameter.PATH),
        ],
        request=None,
        responses={200: WeighingPathVersionSerializer},
    )
    @action(detail=True, methods=['post'], url_path=r'versions/(?P<version_id>[^/.]+)/publish')
    def publish(self, request, pk=None, version_id=None):
        path = self.get_object()
        version = path.versions.filter(pk=version_id).first()
        if not version:
            return error_response('Version introuvable', status_code=404)
        try:
            publish_version(version, user=request.user)
            return success_response('Version publiée', WeighingPathVersionSerializer(version).data)
        except PathError as e:
            return error_response(str(e))

    def destroy(self, request, *args, **kwargs):
        path = self.get_object()
        runs_count = LotPathRun.objects.filter(path_version__path=path).count()
        if runs_count:
            return error_response(
                f'Impossible de supprimer ce parcours : {runs_count} opération(s) '
                f'rattachée(s). Archivez-le ou conservez-le pour l’historique.',
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        # Cascade : versions → étapes → champs (pas de runs)
        code = path.code
        path.delete()
        return success_response(f'Parcours {code} et ses étapes ont été supprimés')


class LotPathRunViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = LotPathRun.objects.all()
    serializer_class = LotPathRunSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['lot', 'statut']

    def get_queryset(self):
        qs = LotPathRun.objects.select_related(
            'lot', 'path_version', 'path_version__path'
        ).prefetch_related(
            'step_runs',
            'step_runs__step_def',
            'step_runs__step_def__fields',
        )
        fake = swagger_fake_queryset(self, qs)
        if fake is not None:
            return fake
        return _fail_closed_qs(qs, self.request, tenant_lookup='lot__tenant', site_lookup='lot__site')

    @extend_schema(
        parameters=[
            OpenApiParameter('step_id', OpenApiTypes.UUID, OpenApiParameter.PATH),
        ],
        request=CompleteStepSerializer,
        responses={200: LotPathRunSerializer},
    )
    @action(detail=False, methods=['post'], url_path=r'steps/(?P<step_id>[^/.]+)/complete')
    def complete_step_action(self, request, step_id=None):
        step = LotPathStepRun.objects.select_related('run', 'step_def', 'run__lot').filter(pk=step_id).first()
        if not step:
            return error_response('Étape introuvable', status_code=404)
        ser = CompleteStepSerializer(data=request.data)
        if not ser.is_valid():
            return error_response('Données invalides', ser.errors)
        data = ser.validated_data
        pesee = None
        if data.get('pesee_id'):
            from core.tenant_context import scope_queryset
            pesee = scope_queryset(Pesee.objects.filter(pk=data['pesee_id']), request).first()
        try:
            complete_step(
                step,
                user=request.user,
                observations=data.get('observations', ''),
                validation_ok=data.get('validation_ok'),
                pesee=pesee,
                skip=data.get('skip', False),
                field_values=data.get('field_values') or {},
                poids_kg=data.get('poids_kg'),
                poids_tare_kg=data.get('poids_tare_kg'),
                poids_brut_kg=data.get('poids_brut_kg'),
                ordre_pesee=data.get('ordre_pesee') or '',
            )
            step.run.refresh_from_db()
            return success_response('Étape traitée', LotPathRunSerializer(step.run).data)
        except PathError as e:
            return error_response(str(e))


class StockLotMagasinViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = StockLotMagasin.objects.all()
    serializer_class = StockLotMagasinSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['lot', 'magasin']
    search_fields = ['lot__code', 'magasin__nom']

    def get_queryset(self):
        qs = StockLotMagasin.objects.select_related('lot', 'lot__produit', 'magasin')
        fake = swagger_fake_queryset(self, qs)
        if fake is not None:
            return fake
        return _fail_closed_qs(
            qs, self.request, tenant_lookup='lot__tenant', site_lookup='lot__site'
        )

    @action(detail=False, methods=['get'])
    def summary(self, request):
        qs = self.get_queryset()
        by_magasin = (
            qs.values('magasin_id', 'magasin__nom')
            .annotate(
                dispo=Sum('quantite_disponible_kg'),
                reserve=Sum('quantite_reservee_kg'),
                transit=Sum('quantite_en_transit_kg'),
            )
        )
        by_produit = (
            qs.values('lot__produit_id', 'lot__produit__nom')
            .annotate(dispo=Sum('quantite_disponible_kg'))
        )
        return success_response('OK', {
            'par_magasin': list(by_magasin),
            'par_produit': list(by_produit),
            'total_dispo': qs.aggregate(t=Sum('quantite_disponible_kg'))['t'] or 0,
        })


class MagasinTransferViewSet(viewsets.ModelViewSet):
    queryset = MagasinTransfer.objects.all()
    serializer_class = MagasinTransferSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['statut', 'magasin_source', 'magasin_destination']
    search_fields = ['reference']
    ordering = ['-created_at']

    def get_queryset(self):
        qs = MagasinTransfer.objects.select_related(
            'magasin_source', 'magasin_destination', 'tenant'
        ).prefetch_related('lignes', 'lignes__lot')
        fake = swagger_fake_queryset(self, qs)
        if fake is not None:
            return fake
        return _fail_closed_qs(qs, self.request, apply_site=False)

    def create(self, request, *args, **kwargs):
        ser = TransferCreateSerializer(data=request.data)
        if not ser.is_valid():
            return error_response('Données invalides', ser.errors)
        tenant, _ = _tenant_site(request)
        if not tenant:
            return error_response('Tenant requis')
        data = ser.validated_data
        src = Magasin.objects.filter(pk=data['magasin_source_id']).first()
        dst = Magasin.objects.filter(pk=data['magasin_destination_id']).first()
        if not src or not dst:
            return error_response('Magasins invalides')
        lignes = []
        for item in data['lignes']:
            lot = Lot.objects.filter(pk=item.get('lot_id')).first()
            if not lot:
                return error_response(f"Lot {item.get('lot_id')} introuvable")
            lignes.append({'lot': lot, 'quantite_kg': item['quantite_kg']})
        try:
            transfer = create_transfer(
                tenant=tenant,
                magasin_source=src,
                magasin_destination=dst,
                lignes=lignes,
                user=request.user,
                observations=data.get('observations', ''),
                date_transfert=data.get('date_transfert'),
            )
            return success_response(
                'Transfert créé',
                MagasinTransferSerializer(transfer).data,
                status_code=status.HTTP_201_CREATED,
            )
        except TransferError as e:
            return error_response(str(e))

    @action(detail=True, methods=['post'])
    def valider(self, request, pk=None):
        try:
            t = valider_transfer(self.get_object(), user=request.user)
            return success_response('Validé', MagasinTransferSerializer(t).data)
        except TransferError as e:
            return error_response(str(e))

    @action(detail=True, methods=['post'])
    def expedier(self, request, pk=None):
        try:
            t = expedier_transfer(self.get_object(), user=request.user)
            return success_response('Expédié', MagasinTransferSerializer(t).data)
        except (TransferError, StockLotError) as e:
            return error_response(str(e))

    @action(detail=True, methods=['post'])
    def receptionner(self, request, pk=None):
        try:
            t = receptionner_transfer(self.get_object(), user=request.user)
            return success_response('Réceptionné', MagasinTransferSerializer(t).data)
        except (TransferError, StockLotError) as e:
            return error_response(str(e))

    @action(detail=True, methods=['post'])
    def annuler(self, request, pk=None):
        try:
            t = annuler_transfer(self.get_object(), user=request.user)
            return success_response('Annulé', MagasinTransferSerializer(t).data)
        except TransferError as e:
            return error_response(str(e))


class SalesDossierViewSet(viewsets.ModelViewSet):
    queryset = SalesDossier.objects.all()
    serializer_class = SalesDossierSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['statut', 'type_operation', 'client', 'produit']
    search_fields = ['numero', 'reference_contrat']
    ordering = ['-created_at']

    def get_queryset(self):
        qs = SalesDossier.objects.select_related(
            'client', 'produit', 'site', 'tenant'
        ).prefetch_related('lignes', 'lignes__lot', 'lignes__magasin', 'etapes', 'factures')
        fake = swagger_fake_queryset(self, qs)
        if fake is not None:
            return fake
        return _fail_closed_qs(qs, self.request)

    def create(self, request, *args, **kwargs):
        ser = SalesDossierCreateSerializer(data=request.data)
        if not ser.is_valid():
            return error_response('Données invalides', ser.errors)
        tenant, site = _tenant_site(request)
        if not tenant or not site:
            return error_response('Tenant/site requis')
        data = ser.validated_data
        lignes = []
        for item in data.get('lignes') or []:
            lot = Lot.objects.filter(pk=item.get('lot_id')).first()
            magasin = Magasin.objects.filter(pk=item.get('magasin_id')).first()
            if not lot or not magasin:
                return error_response('Lot ou magasin invalide')
            lignes.append({
                'lot': lot,
                'magasin': magasin,
                'quantite_kg': item['quantite_kg'],
                'prix_unitaire': item.get('prix_unitaire', 0),
                'montant_forfait': item.get('montant_forfait', 0),
                'mode_tarification': item.get('mode_tarification'),
            })
        try:
            dossier = create_dossier(
                tenant=tenant,
                site=site,
                type_operation=data['type_operation'],
                client=Client.objects.filter(pk=data['client_id']).first() if data.get('client_id') else None,
                produit=Produit.objects.filter(pk=data['produit_id']).first() if data.get('produit_id') else None,
                mode_tarification=data.get('mode_tarification', 'TONNAGE'),
                reference_contrat=data.get('reference_contrat', ''),
                observations=data.get('observations', ''),
                user=request.user,
                lignes=lignes,
            )
            return success_response(
                'Dossier créé',
                SalesDossierSerializer(dossier).data,
                status_code=status.HTTP_201_CREATED,
            )
        except SalesError as e:
            return error_response(str(e))

    @action(detail=True, methods=['post'], url_path='add-line')
    def add_line_action(self, request, pk=None):
        dossier = self.get_object()
        ser = SalesLineCreateSerializer(data=request.data)
        if not ser.is_valid():
            return error_response('Données invalides', ser.errors)
        data = ser.validated_data
        lot = Lot.objects.filter(pk=data['lot_id']).first()
        magasin = Magasin.objects.filter(pk=data['magasin_id']).first()
        if not lot or not magasin:
            return error_response('Lot ou magasin invalide')
        try:
            add_line(
                dossier,
                lot=lot,
                magasin=magasin,
                quantite_kg=data['quantite_kg'],
                prix_unitaire=data.get('prix_unitaire', 0),
                montant_forfait=data.get('montant_forfait', 0),
                mode=data.get('mode_tarification'),
                user=request.user,
            )
            dossier.refresh_from_db()
            return success_response('Ligne ajoutée', SalesDossierSerializer(dossier).data)
        except (SalesError, StockLotError) as e:
            return error_response(str(e))

    @action(detail=True, methods=['post'])
    def valider(self, request, pk=None):
        try:
            d = valider_dossier(self.get_object(), user=request.user)
            return success_response('Validé', SalesDossierSerializer(d).data)
        except SalesError as e:
            return error_response(str(e))

    @action(detail=True, methods=['post'])
    def confirmer(self, request, pk=None):
        tax = Decimal(str(request.data.get('tax_rate', 0)))
        try:
            d, inv = confirmer_dossier(self.get_object(), user=request.user, tax_rate=tax)
            return success_response(
                'Confirmé',
                {'dossier': SalesDossierSerializer(d).data, 'facture': InvoiceSerializer(inv).data},
            )
        except (SalesError, StockLotError) as e:
            return error_response(str(e))

    @action(detail=True, methods=['post'])
    def annuler(self, request, pk=None):
        try:
            d = annuler_dossier(self.get_object(), user=request.user)
            return success_response('Annulé', SalesDossierSerializer(d).data)
        except SalesError as e:
            return error_response(str(e))

    @extend_schema(
        parameters=[
            OpenApiParameter('step_id', OpenApiTypes.UUID, OpenApiParameter.PATH),
        ],
        request=None,
        responses={200: SalesDossierSerializer},
    )
    @action(detail=True, methods=['post'], url_path=r'etapes/(?P<step_id>[^/.]+)/complete')
    def complete_etape(self, request, pk=None, step_id=None):
        dossier = self.get_object()
        step = dossier.etapes.filter(pk=step_id).first()
        if not step:
            return error_response('Étape introuvable', status_code=404)
        complete_sales_step(step, user=request.user, commentaires=request.data.get('commentaires', ''))
        dossier.refresh_from_db()
        return success_response('Étape terminée', SalesDossierSerializer(dossier).data)


class TariffConfigViewSet(viewsets.ModelViewSet):
    queryset = TariffConfig.objects.all()
    serializer_class = TariffConfigSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['produit', 'mode', 'is_active']

    def get_queryset(self):
        qs = TariffConfig.objects.select_related('produit', 'tenant')
        fake = swagger_fake_queryset(self, qs)
        if fake is not None:
            return fake
        return _fail_closed_qs(qs, self.request, apply_site=False)

    def perform_create(self, serializer):
        tenant, _ = _tenant_site(self.request)
        serializer.save(tenant=tenant)


class CodeSequenceConfigViewSet(viewsets.ModelViewSet):
    queryset = CodeSequenceConfig.objects.all()
    serializer_class = CodeSequenceConfigSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['entity_type', 'is_active']

    def get_queryset(self):
        qs = CodeSequenceConfig.objects.all()
        fake = swagger_fake_queryset(self, qs)
        if fake is not None:
            return fake
        return _fail_closed_qs(qs, self.request, apply_site=False)


class TraceabilityDocumentViewSet(viewsets.ModelViewSet):
    queryset = TraceabilityDocument.objects.all()
    serializer_class = TraceabilityDocumentSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    filterset_fields = ['owner_type', 'lot', 'type_document']

    def get_queryset(self):
        qs = TraceabilityDocument.objects.select_related('lot', 'uploaded_by')
        fake = swagger_fake_queryset(self, qs)
        if fake is not None:
            return fake
        return _fail_closed_qs(qs, self.request, tenant_lookup='lot__tenant', site_lookup='lot__site')

    def perform_create(self, serializer):
        serializer.save(uploaded_by=self.request.user)


class InvoiceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Invoice.objects.all()
    serializer_class = InvoiceSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    search_fields = ['numero']
    filterset_fields = ['dossier']

    def get_queryset(self):
        qs = Invoice.objects.select_related('dossier', 'tenant')
        fake = swagger_fake_queryset(self, qs)
        if fake is not None:
            return fake
        return _fail_closed_qs(qs, self.request, apply_site=False)


class TraceabilityDashboardViewSet(viewsets.ViewSet):
    """Pilotage agrégé lots / stocks / transferts / ventes."""
    permission_classes = [IsAuthenticated]
    serializer_class = TraceabilityDashboardSerializer

    @extend_schema(responses={200: TraceabilityDashboardSerializer})
    def list(self, request):
        tenant, site = _tenant_site(request)
        lots = Lot.objects.all()
        transfers = MagasinTransfer.objects.all()
        dossiers = SalesDossier.objects.all()
        stocks = StockLotMagasin.objects.all()
        if tenant:
            lots = lots.filter(tenant=tenant)
            transfers = transfers.filter(tenant=tenant)
            dossiers = dossiers.filter(tenant=tenant)
            stocks = stocks.filter(lot__tenant=tenant)
        elif not _is_platform_user(request.user):
            lots = lots.none()
            transfers = transfers.none()
            dossiers = dossiers.none()
            stocks = stocks.none()
        if site:
            lots = lots.filter(site=site)
            dossiers = dossiers.filter(site=site)
            stocks = stocks.filter(lot__site=site)

        by_statut = {}
        for row in lots.values('statut').annotate(c=Sum('id')):
            # Sum on id is wrong — use count via values
            pass
        from django.db.models import Count
        by_statut = {r['statut']: r['c'] for r in lots.values('statut').annotate(c=Count('id'))}
        data = {
            'lots': {
                'total': lots.count(),
                'par_statut': by_statut,
                'quantite_disponible_kg': lots.aggregate(t=Sum('quantite_disponible_kg'))['t'] or 0,
            },
            'stocks_lot': {
                'disponible_kg': stocks.aggregate(t=Sum('quantite_disponible_kg'))['t'] or 0,
                'reserve_kg': stocks.aggregate(t=Sum('quantite_reservee_kg'))['t'] or 0,
                'transit_kg': stocks.aggregate(t=Sum('quantite_en_transit_kg'))['t'] or 0,
            },
            'transferts': {
                'total': transfers.count(),
                'en_cours': transfers.filter(statut__in=['VALIDE', 'EXPEDIE']).count(),
            },
            'dossiers': {
                'total': dossiers.count(),
                'ouverts': dossiers.exclude(statut__in=['CONFIRME', 'ANNULE']).count(),
                'montant_net': dossiers.filter(statut='CONFIRME').aggregate(
                    t=Sum('montant_net')
                )['t'] or 0,
            },
        }
        return success_response('OK', data)


# Hook hybride pour rattachement pesée
def attach_lot_after_pesee_create(pesee, request_data, user):
    lot_id = request_data.get('lot_id') or request_data.get('lot')
    try:
        return ensure_lot_for_pesee(pesee, lot_id=lot_id, user=user)
    except LotError as e:
        logger.warning('Rattachement lot pesée %s: %s', pesee.reference, e)
        return None
