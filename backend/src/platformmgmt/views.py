"""
Vues pour la gestion de la plateforme multi-tenant.
"""
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema
from core.openapi import PlatformEnvelopeSerializer, ReasonSerializer, EmptySerializer
from django.shortcuts import get_object_or_404
from django.db import transaction, models
from django.utils import timezone
from django.conf import settings

from sitesmgmt.models import Tenant, Site
from accounts.models import User
from .models import PlatformRole, TenantCreationLog, TenantInvitation, PlatformAuditLog, PlatformConfiguration
from .permissions import (
    IsPlatformSuperAdmin, IsPlatformAdmin, IsPlatformSupport,
    CanManageTenant, CanCreateTenant, CanAccessPlatformAudit
)
from .services import (
    create_tenant_with_admin, create_tenant_invitation, accept_tenant_invitation,
    get_tenant_statistics, get_platform_statistics, log_platform_action
)
from .serializers import (
    TenantSerializer, TenantCreateSerializer, TenantDetailSerializer,
    TenantInvitationSerializer, TenantInvitationCreateSerializer,
    PlatformRoleSerializer, PlatformAuditLogSerializer,
    PlatformConfigurationSerializer, TenantStatisticsSerializer
)
from .simple_user_serializer import UserListSerializer


class PlatformResponse:
    """Classe de réponse standardisée pour la plateforme."""
    
    @staticmethod
    def success(data=None, message="", status_code=200):
        return Response({
            'success': True,
            'message': message,
            'data': data
        }, status=status_code)
    
    @staticmethod
    def error(message="", code="", status_code=400):
        return Response({
            'success': False,
            'message': message,
            'code': code
        }, status=status_code)
    
    @staticmethod
    def created(data=None, message="", status_code=201):
        return Response({
            'success': True,
            'message': message,
            'data': data
        }, status=status_code)


# ============================================================================
# GESTION DES TENANTS
# ============================================================================

class TenantListView(generics.ListCreateAPIView):
    """
    Liste et création des tenants (admin plateforme seulement).
    """
    serializer_class = TenantSerializer
    permission_classes = [IsAuthenticated, CanManageTenant]
    
    def get_queryset(self):
        """Filtrer les tenants selon les permissions."""
        if IsPlatformSuperAdmin().has_permission(self.request, self):
            return Tenant.objects.all().order_by('-created_at')
        elif IsPlatformAdmin().has_permission(self.request, self):
            return Tenant.objects.filter(is_active=True).order_by('-created_at')
        else:
            return Tenant.objects.none()
    
    def get_serializer_class(self):
        """Utiliser le bon serializer selon la méthode."""
        if self.request.method == 'POST':
            return TenantCreateSerializer
        return TenantSerializer
    
    def create(self, request, *args, **kwargs):
        """Créer un tenant avec son administrateur."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Extraire les données
        tenant_data = serializer.validated_data['tenant']
        admin_data = serializer.validated_data['admin']
        default_site_data = serializer.validated_data['default_site']
        
        # Créer le tenant avec l'admin
        result = create_tenant_with_admin(
            tenant_data=tenant_data,
            admin_data=admin_data,
            default_site_data=default_site_data,
            created_by=request.user,
            request=request
        )
        
        if result['success']:
            return PlatformResponse.created(
                data={
                    'tenant': TenantSerializer(result['tenant']).data,
                    'admin': {
                        'id': result['admin_user'].id,
                        'username': result['admin_user'].username,
                        'email': result['admin_user'].email,
                        'first_name': result['admin_user'].first_name,
                        'last_name': result['admin_user'].last_name,
                        'is_active': result['admin_user'].is_active
                    },
                    'default_site': {
                        'id': result['default_site'].id,
                        'name': result['default_site'].name,
                        'code': result['default_site'].code,
                        'site_type': result['default_site'].site_type,
                        'is_active': result['default_site'].is_active
                    },
                    'email_sent': result['email_sent']
                },
                message=f"Tenant {result['tenant'].name} créé avec succès"
            )
        else:
            return PlatformResponse.error(
                message=f"Erreur lors de la création du tenant: {result['error']}",
                code="TENANT_CREATION_ERROR",
                status_code=500
            )


class TenantDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Détail, modification et suppression d'un tenant.
    """
    serializer_class = TenantDetailSerializer
    permission_classes = [IsAuthenticated, CanManageTenant]
    
    def get_queryset(self):
        """Filtrer les tenants selon les permissions."""
        if IsPlatformSuperAdmin().has_permission(self.request, self):
            return Tenant.objects.all()
        elif IsPlatformAdmin().has_permission(self.request, self):
            return Tenant.objects.filter(is_active=True)
        else:
            return Tenant.objects.none()
    
    def update(self, request, *args, **kwargs):
        """Mettre à jour un tenant."""
        instance = self.get_object()
        
        # Utiliser le serializer spécifique pour la mise à jour
        from .serializers import TenantUpdateSerializer
        serializer = TenantUpdateSerializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        
        # Logger l'action
        log_platform_action(
            user=request.user,
            action='TENANT_UPDATED',
            resource_type='tenant',
            resource_id=instance.id,
            resource_name=instance.name,
            details={
                'tenant_name': instance.name,
                'tenant_code': instance.code,
                'updated_fields': list(request.data.keys())
            },
            request=request
        )
        
        tenant = serializer.save()
        return PlatformResponse.success(
            data=TenantDetailSerializer(tenant).data,
            message=f"Tenant {tenant.name} mis à jour avec succès"
        )
    
    def destroy(self, request, *args, **kwargs):
        """Supprimer un tenant (soft delete)."""
        instance = self.get_object()
        
        # Logger l'action
        log_platform_action(
            user=request.user,
            action='TENANT_DELETED',
            resource_type='tenant',
            resource_id=instance.id,
            resource_name=instance.name,
            details={
                'tenant_name': instance.name,
                'tenant_code': instance.code
            },
            request=request
        )
        
        # Soft delete : désactiver le tenant
        instance.is_active = False
        instance.save()
        
        return PlatformResponse.success(
            message=f"Tenant {instance.name} supprimé avec succès"
        )


# ============================================================================
# ACTIONS SPÉCIFIQUES SUR LES TENANTS
# ============================================================================

@extend_schema(request=ReasonSerializer, responses={200: PlatformEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated, CanManageTenant])
def deactivate_tenant(request, tenant_id):
    """
    Désactiver un tenant (alias pour block_tenant - uniformisation).
    Cette fonction est maintenant un alias de block_tenant pour compatibilité.
    """
    # Rediriger vers block_tenant avec la raison
    reason = request.data.get('reason', 'Désactivation manuelle')
    return block_tenant(request, tenant_id)


@extend_schema(request=ReasonSerializer, responses={200: PlatformEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated, CanManageTenant])
def block_tenant(request, tenant_id):
    """
    Bloquer un tenant avec motif.
    Endpoint: POST /api/v1/platform/tenants/{tenant_id}/block/
    """
    try:
        tenant = get_object_or_404(Tenant, id=tenant_id)
        reason = request.data.get('reason', '')
        
        if not reason or not reason.strip():
            return PlatformResponse.error(
                message="Le motif du blocage est requis",
                code="REASON_REQUIRED",
                status_code=400
            )
        
        # Vérifier si le tenant est déjà bloqué
        if tenant.is_blocked:
            return PlatformResponse.error(
                message=f"Le tenant {tenant.name} est déjà bloqué",
                code="TENANT_ALREADY_BLOCKED",
                status_code=400
            )
        
        # Logger l'action
        log_platform_action(
            user=request.user,
            action='TENANT_BLOCKED',
            resource_type='tenant',
            resource_id=tenant.id,
            resource_name=tenant.name,
            details={
                'tenant_name': tenant.name,
                'tenant_code': tenant.code,
                'reason': reason
            },
            request=request
        )
        
        # Bloquer et désactiver le tenant (uniformisation)
        tenant.is_blocked = True
        tenant.is_active = False  # Désactiver aussi
        tenant.blocked_at = timezone.now()
        tenant.blocked_by = request.user
        tenant.block_reason = reason
        tenant.save()
        
        return PlatformResponse.success(
            data=TenantDetailSerializer(tenant).data,
            message=f"Tenant {tenant.name} bloqué avec succès"
        )
        
    except Exception as e:
        return PlatformResponse.error(
            message=f"Erreur lors du blocage du tenant: {str(e)}",
            code="BLOCK_ERROR",
            status_code=500
        )


@extend_schema(request=EmptySerializer, responses={200: PlatformEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated, CanManageTenant])
def unblock_tenant(request, tenant_id):
    """
    Débloquer un tenant.
    Endpoint: POST /api/v1/platform/tenants/{tenant_id}/unblock/
    """
    try:
        tenant = get_object_or_404(Tenant, id=tenant_id)
        
        # Vérifier si le tenant est déjà débloqué
        if not tenant.is_blocked:
            return PlatformResponse.error(
                message=f"Le tenant {tenant.name} n'est pas bloqué",
                code="TENANT_NOT_BLOCKED",
                status_code=400
            )
        
        # Logger l'action
        log_platform_action(
            user=request.user,
            action='TENANT_UNBLOCKED',
            resource_type='tenant',
            resource_id=tenant.id,
            resource_name=tenant.name,
            details={
                'tenant_name': tenant.name,
                'tenant_code': tenant.code,
                'previous_block_reason': tenant.block_reason
            },
            request=request
        )
        
        # Débloquer et réactiver le tenant (uniformisation)
        tenant.is_blocked = False
        tenant.is_active = True  # Réactiver aussi
        tenant.blocked_at = None
        tenant.blocked_by = None
        previous_reason = tenant.block_reason
        tenant.block_reason = None
        tenant.save()
        
        return PlatformResponse.success(
            data=TenantDetailSerializer(tenant).data,
            message=f"Tenant {tenant.name} débloqué avec succès"
        )
        
    except Exception as e:
        return PlatformResponse.error(
            message=f"Erreur lors du déblocage du tenant: {str(e)}",
            code="UNBLOCK_ERROR",
            status_code=500
        )


@extend_schema(request=EmptySerializer, responses={200: PlatformEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPlatformSuperAdmin])
def delete_tenant(request, tenant_id):
    """
    Supprimer définitivement un tenant (hard delete).
    Vérifie d'abord s'il n'y a pas de dépendances.
    """
    try:
        tenant = get_object_or_404(Tenant, id=tenant_id)
        
        # Vérifier les dépendances
        from sitesmgmt.models import Site, UserSiteAssignment
        from .models import TenantUser
        
        # Compter les sites actifs
        sites_count = Site.objects.filter(tenant=tenant, is_active=True).count()
        
        # Compter les utilisateurs du tenant
        tenant_users_count = TenantUser.objects.filter(tenant=tenant).count()
        
        # Compter les assignations de sites
        site_assignments_count = UserSiteAssignment.objects.filter(
            site__tenant=tenant
        ).count()
        
        # Si il y a des dépendances, proposer la désactivation
        if sites_count > 0 or tenant_users_count > 0 or site_assignments_count > 0:
            return PlatformResponse.error(
                message=f"Impossible de supprimer le tenant {tenant.name}. Il contient des dépendances actives.",
                code="TENANT_HAS_DEPENDENCIES",
                status_code=400,
                data={
                    'tenant_name': tenant.name,
                    'dependencies': {
                        'sites_count': sites_count,
                        'tenant_users_count': tenant_users_count,
                        'site_assignments_count': site_assignments_count
                    },
                    'suggestion': 'Utilisez la désactivation au lieu de la suppression'
                }
            )
        
        # Logger l'action avant suppression
        log_platform_action(
            user=request.user,
            action='TENANT_HARD_DELETED',
            resource_type='tenant',
            resource_id=tenant.id,
            resource_name=tenant.name,
            details={
                'tenant_name': tenant.name,
                'tenant_code': tenant.code,
                'reason': request.data.get('reason', 'Suppression définitive')
            },
            request=request
        )
        
        # Supprimer définitivement le tenant
        tenant_name = tenant.name
        tenant.delete()
        
        return PlatformResponse.success(
            message=f"Tenant {tenant_name} supprimé définitivement avec succès"
        )
        
    except Exception as e:
        return PlatformResponse.error(
            message=f"Erreur lors de la suppression du tenant: {str(e)}",
            code="TENANT_DELETION_ERROR",
            status_code=500
        )


@extend_schema(responses={200: PlatformEnvelopeSerializer})
@api_view(['GET'])
@permission_classes([IsAuthenticated, CanManageTenant])
def tenant_dependencies(request, tenant_id):
    """
    Vérifier les dépendances d'un tenant avant suppression.
    """
    try:
        tenant = get_object_or_404(Tenant, id=tenant_id)
        
        # Vérifier les permissions
        if not IsPlatformSuperAdmin().has_permission(request, None):
            if not IsPlatformAdmin().has_permission(request, None):
                return PlatformResponse.error(
                    message="Accès refusé",
                    code="ACCESS_DENIED",
                    status_code=403
                )
        
        # Compter les dépendances
        from sitesmgmt.models import Site, UserSiteAssignment
        from .models import TenantUser
        
        # Sites actifs
        sites = Site.objects.filter(tenant=tenant, is_active=True)
        sites_data = [{
            'id': site.id,
            'name': site.name,
            'code': site.code,
            'site_type': site.site_type
        } for site in sites]
        
        # Utilisateurs du tenant
        tenant_users = TenantUser.objects.filter(tenant=tenant)
        users_data = [{
            'id': tu.id,
            'user_id': tu.user_id,
            'role': tu.role,
            'created_at': tu.created_at
        } for tu in tenant_users]
        
        # Assignations de sites
        site_assignments = UserSiteAssignment.objects.filter(site__tenant=tenant)
        assignments_data = [{
            'id': assignment.id,
            'user_id': assignment.user_id,
            'site_id': assignment.site_id,
            'role_id': assignment.role_id
        } for assignment in site_assignments]
        
        dependencies = {
            'tenant': {
                'id': tenant.id,
                'name': tenant.name,
                'code': tenant.code,
                'is_active': tenant.is_active
            },
            'sites': {
                'count': len(sites_data),
                'data': sites_data
            },
            'tenant_users': {
                'count': len(users_data),
                'data': users_data
            },
            'site_assignments': {
                'count': len(assignments_data),
                'data': assignments_data
            },
            'can_delete': len(sites_data) == 0 and len(users_data) == 0 and len(assignments_data) == 0
        }
        
        return PlatformResponse.success(
            data=dependencies,
            message=f"Dépendances du tenant {tenant.name} récupérées avec succès"
        )
        
    except Exception as e:
        return PlatformResponse.error(
            message=f"Erreur lors de la vérification des dépendances: {str(e)}",
            code="DEPENDENCIES_CHECK_ERROR",
            status_code=500
        )


# ============================================================================
# STATISTIQUES
# ============================================================================

@extend_schema(responses={200: PlatformEnvelopeSerializer})
@api_view(['GET'])
@permission_classes([IsAuthenticated, IsPlatformAdmin])
def platform_statistics(request):
    """
    Récupérer les statistiques globales de la plateforme.
    """
    stats = get_platform_statistics()
    
    if stats:
        return PlatformResponse.success(
            data=stats,
            message="Statistiques de la plateforme récupérées avec succès"
        )
    else:
        return PlatformResponse.error(
            message="Erreur lors de la récupération des statistiques",
            code="STATS_ERROR",
            status_code=500
        )


@extend_schema(responses={200: PlatformEnvelopeSerializer})
@api_view(['GET'])
@permission_classes([IsAuthenticated, CanManageTenant])
def tenant_statistics(request, tenant_id):
    """
    Récupérer les statistiques d'un tenant.
    """
    tenant = get_object_or_404(Tenant, id=tenant_id)
    
    # Vérifier les permissions
    if not IsPlatformSuperAdmin().has_permission(request, None):
        if not IsPlatformAdmin().has_permission(request, None):
            return PlatformResponse.error(
                message="Accès refusé",
                code="ACCESS_DENIED",
                status_code=403
            )
    
    stats = get_tenant_statistics(tenant)
    
    if stats:
        return PlatformResponse.success(
            data=stats,
            message=f"Statistiques du tenant {tenant.name} récupérées avec succès"
        )
    else:
        return PlatformResponse.error(
            message="Erreur lors de la récupération des statistiques",
            code="STATS_ERROR",
            status_code=500
        )


# ============================================================================
# GESTION DES INVITATIONS
# ============================================================================

class TenantInvitationListView(generics.ListCreateAPIView):
    """
    Liste et création des invitations de tenant.
    """
    serializer_class = TenantInvitationSerializer
    permission_classes = [IsAuthenticated, CanManageTenant]
    
    def get_queryset(self):
        """Filtrer les invitations selon les permissions."""
        if IsPlatformSuperAdmin().has_permission(self.request, self):
            return TenantInvitation.objects.all().order_by('-created_at')
        else:
            return TenantInvitation.objects.none()
    
    def get_serializer_class(self):
        """Utiliser le bon serializer selon la méthode."""
        if self.request.method == 'POST':
            return TenantInvitationCreateSerializer
        return TenantInvitationSerializer
    
    def create(self, request, *args, **kwargs):
        """Créer une invitation de tenant."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Extraire les données
        tenant_id = serializer.validated_data['tenant_id']
        email = serializer.validated_data['email']
        role_name = serializer.validated_data['role']
        site_id = serializer.validated_data.get('site_id')
        
        # Récupérer les objets
        tenant = get_object_or_404(Tenant, id=tenant_id)
        site = get_object_or_404(Site, id=site_id) if site_id else None
        
        # Créer l'invitation
        result = create_tenant_invitation(
            tenant=tenant,
            email=email,
            role_name=role_name,
            site=site,
            invited_by=request.user,
            request=request
        )
        
        if result['success']:
            return PlatformResponse.created(
                data=TenantInvitationSerializer(result['invitation']).data,
                message=f"Invitation envoyée à {email}"
            )
        else:
            return PlatformResponse.error(
                message=f"Erreur lors de la création de l'invitation: {result['error']}",
                code="INVITATION_ERROR",
                status_code=500
            )


@extend_schema(request=EmptySerializer, responses={200: PlatformEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def accept_invitation(request, token):
    """
    Accepter une invitation de tenant.
    """
    result = accept_tenant_invitation(token, request.user, request)
    
    if result['success']:
        return PlatformResponse.success(
            data={
                'tenant': {
                    'id': result['tenant'].id,
                    'name': result['tenant'].name,
                    'code': result['tenant'].code
                },
                'role': {
                    'name': result['role'].name,
                    'display_name': result['role'].display_name
                },
                'site': {
                    'id': result['site'].id,
                    'name': result['site'].name,
                    'code': result['site'].code
                } if result['site'] else None
            },
            message="Invitation acceptée avec succès"
        )
    else:
        return PlatformResponse.error(
            message=result['error'],
            code="INVITATION_ERROR",
            status_code=400
        )


# ============================================================================
# AUDIT ET LOGS
# ============================================================================

class PlatformAuditLogListView(generics.ListAPIView):
    """
    Liste des logs d'audit de la plateforme (super admin seulement).
    """
    serializer_class = PlatformAuditLogSerializer
    permission_classes = [IsAuthenticated, CanAccessPlatformAudit]
    
    def get_queryset(self):
        """Filtrer les logs selon les paramètres."""
        queryset = PlatformAuditLog.objects.all().order_by('-timestamp')
        
        # Filtres optionnels
        user_id = self.request.query_params.get('user_id')
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        
        action = self.request.query_params.get('action')
        if action:
            queryset = queryset.filter(action__icontains=action)
        
        resource_type = self.request.query_params.get('resource_type')
        if resource_type:
            queryset = queryset.filter(resource_type=resource_type)
        
        return queryset


# ============================================================================
# CONFIGURATION DE LA PLATEFORME
# ============================================================================

class PlatformConfigurationListView(generics.ListCreateAPIView):
    """
    Liste et création des configurations de la plateforme.
    """
    serializer_class = PlatformConfigurationSerializer
    permission_classes = [IsAuthenticated, IsPlatformAdmin]
    
    def get_queryset(self):
        return PlatformConfiguration.objects.filter(is_active=True).order_by('key')


class PlatformConfigurationDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Détail, modification et suppression d'une configuration.
    """
    serializer_class = PlatformConfigurationSerializer
    permission_classes = [IsAuthenticated, IsPlatformAdmin]
    
    def get_queryset(self):
        return PlatformConfiguration.objects.filter(is_active=True)
    
    def update(self, request, *args, **kwargs):
        """Mettre à jour une configuration."""
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        
        # Ajouter l'utilisateur qui a modifié
        serializer.validated_data['updated_by'] = request.user
        
        config = serializer.save()
        return PlatformResponse.success(
            data=PlatformConfigurationSerializer(config).data,
            message=f"Configuration {config.key} mise à jour avec succès"
        )


# ============================================================================
# RÔLES DE LA PLATEFORME
# ============================================================================

class PlatformRoleListView(generics.ListAPIView):
    """
    Liste des rôles de la plateforme.
    """
    serializer_class = PlatformRoleSerializer
    permission_classes = [IsAuthenticated, IsPlatformSupport]
    
    def get_queryset(self):
        return PlatformRole.objects.filter(is_active=True).order_by('level', 'name')


# ============================================================================
# ENDPOINTS UTILITAIRES
# ============================================================================

@extend_schema(responses={200: PlatformEnvelopeSerializer})
@api_view(['GET'])
@permission_classes([IsAuthenticated, IsPlatformAdmin])
def platform_health_check(request):
    """
    Vérification de l'état de santé de la plateforme.
    """
    try:
        # Vérifications basiques
        tenant_count = Tenant.objects.filter(is_active=True).count()
        site_count = Site.objects.filter(is_active=True).count()
        
        health_data = {
            'status': 'healthy',
            'timestamp': timezone.now(),
            'checks': {
                'database': 'ok',
                'tenants_active': tenant_count,
                'sites_active': site_count
            }
        }
        
        return PlatformResponse.success(
            data=health_data,
            message="Plateforme opérationnelle"
        )
        
    except Exception as e:
        return PlatformResponse.error(
            message=f"Erreur de santé de la plateforme: {str(e)}",
            code="HEALTH_CHECK_ERROR",
            status_code=500
        )


@extend_schema(responses={200: PlatformEnvelopeSerializer})
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def platform_version(request):
    """
    Informations sur la version de la plateforme.
    """
    try:
        version_data = {
            'version': getattr(settings, 'PLATFORM_VERSION', '1.0.0'),
            'build': getattr(settings, 'PLATFORM_BUILD', 'unknown'),
            'environment': getattr(settings, 'ENVIRONMENT', 'development'),
            'last_updated': timezone.now()
        }
        
        return PlatformResponse.success(
            data=version_data,
            message="Informations de version récupérées"
        )
        
    except Exception as e:
        return PlatformResponse.error(
            message=f"Erreur lors de la récupération de la version: {str(e)}",
            code="VERSION_ERROR",
            status_code=500
        )


class UserListView(generics.ListAPIView):
    """
    Vue pour lister tous les utilisateurs avec pagination et recherche.
    GET /api/v1/platform/users/?page=1&size=20&search=terme
    """
    serializer_class = UserListSerializer
    permission_classes = [IsAuthenticated, IsPlatformAdmin]
    
    def get_queryset(self):
        """Récupérer les utilisateurs avec filtrage."""
        queryset = User.objects.all().order_by('-date_joined')
        
        # Filtrage par recherche
        search = self.request.query_params.get('search', '')
        if search:
            queryset = queryset.filter(
                models.Q(username__icontains=search) |
                models.Q(first_name__icontains=search) |
                models.Q(last_name__icontains=search) |
                models.Q(email__icontains=search)
            )
        
        return queryset
    
    def list(self, request, *args, **kwargs):
        """Personnaliser la réponse pour inclure la pagination."""
        try:
            # Paramètres de pagination
            page = int(request.query_params.get('page', 1))
            size = int(request.query_params.get('size', 20))
            
            # Validation des paramètres
            if page < 1:
                page = 1
            if size < 1 or size > 100:
                size = 20
            
            # Calculer l'offset
            offset = (page - 1) * size
            
            # Récupérer les données
            queryset = self.get_queryset()
            total_count = queryset.count()
            
            # Pagination
            users = queryset[offset:offset + size]
            
            # Sérialiser les données
            serializer = self.get_serializer(users, many=True)
            
            # Préparer la réponse
            response_data = {
                'count': total_count,
                'next': f"?page={page + 1}&size={size}" if offset + size < total_count else None,
                'previous': f"?page={page - 1}&size={size}" if page > 1 else None,
                'results': serializer.data
            }
            
            return PlatformResponse.success(
                data=response_data,
                message=f"Liste des utilisateurs récupérée ({len(users)} sur {total_count})"
            )
            
        except Exception as e:
            return PlatformResponse.error(
                message=f"Erreur lors de la récupération des utilisateurs: {str(e)}",
                code="USER_LIST_ERROR",
                status_code=500
            )


