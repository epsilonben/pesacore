"""
Views for sitesmgmt app.
"""
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from django.conf import settings
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.utils import timezone
from rest_framework.decorators import action
from core.openapi import (
    ApiEnvelopeSerializer,
    EmptySerializer,
    ReasonSerializer,
    SiteCodeSerializer,
    swagger_fake_queryset,
)
from rest_framework.response import Response
from rest_framework import status

from core.permissions import HasPermission
from core.tenant_context import (
    assigned_tenant_ids,
    attach_tenant_context,
    is_platform_operator,
    user_can_access_tenant,
)

from .models import Site, Tenant, SiteSwitchLog
from .adapters import UserSiteAdapter
from .models import UserSiteAssignment
from .serializers import (
    SiteSerializer, SiteCreateSerializer, MySitesSerializer, SiteAssignmentSerializer,
    TenantSerializer, SiteSwitchSerializer, SiteCreateAdminSerializer
)
from drf_spectacular.utils import extend_schema
# from .permissions import (
#     HasSiteContext, IsSiteAdmin, CanManageSite, CanSwitchSite,
#     SiteScopedQuerySetMixin
# )
# from core.utils.responses import APIResponse

# Classe de reponse simple en attendant
class APIResponse:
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
    
    @staticmethod
    def deleted(message="", status_code=200):
        return Response({
            'success': True,
            'message': message
        }, status=status_code)
    
    @staticmethod
    def not_found(message="", status_code=404):
        return Response({
            'success': False,
            'message': message
        }, status=status_code)


class SiteListView(generics.ListCreateAPIView):
    """
    List and create sites (admin only).
    """
    serializer_class = SiteSerializer
    permission_classes = [IsAdminUser]
    queryset = Site.objects.all()
    
    def get_serializer_class(self):
        """
        Use different serializer for create.
        """
        if self.request.method == 'POST':
            return SiteCreateSerializer
        return SiteSerializer
    
    def create(self, request, *args, **kwargs):
        """
        Create site and return response.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        site = serializer.save()
        
        return APIResponse.created(
            data=SiteSerializer(site).data,
            message="Site cree avec succes"
        )


class SiteDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update and delete site (admin only).
    """
    serializer_class = SiteSerializer
    permission_classes = [IsAdminUser]
    queryset = Site.objects.all()
    
    def update(self, request, *args, **kwargs):
        """
        Update site and return response.
        """
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        site = serializer.save()
        
        return APIResponse.success(
            data=SiteSerializer(site).data,
            message="Site mis a jour avec succes"
        )
    
    def destroy(self, request, *args, **kwargs):
        """
        Delete site and return response.
        """
        instance = self.get_object()
        instance.delete()
        
        return APIResponse.deleted(message="Site supprime avec succes")


class MySitesView(generics.ListAPIView):
    """
    Get current user's accessible sites.
    Endpoint: GET /api/v1/sites/my-sites/
    """
    serializer_class = MySitesSerializer
    permission_classes = [IsAuthenticated]
    queryset = UserSiteAssignment.objects.none()
    
    def get_queryset(self):
        """
        Get user's sites with tenant information using UserSiteAssignment.
        """
        from .models import UserSiteAssignment

        fake = swagger_fake_queryset(self, UserSiteAssignment.objects.all())
        if fake is not None:
            return fake
        
        # Récupérer les assignations actives de l'utilisateur
        assignments = UserSiteAssignment.objects.filter(
            user=self.request.user,
            is_active=True,
            site__is_active=True
        ).select_related('site', 'site__tenant', 'role')
        
        # Convertir en format compatible avec l'adaptateur
        user_sites = []
        for assignment in assignments:
            user_site = type('UserSite', (), {
                'id': assignment.id,
                'user': assignment.user,
                'site': assignment.site,
                'role_on_site': assignment.role.name,
                'is_active': assignment.is_active,
                'is_default': assignment.is_default,
                'assigned_at': assignment.created_at,
                'assigned_by': assignment.created_by
            })()
            user_sites.append(user_site)
        
        return user_sites


class ActiveSiteView(generics.RetrieveAPIView):
    """
    Get current active site.
    Endpoint: GET /api/v1/sites/active/
    """
    serializer_class = SiteSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        """
        Return the active site from request context.
        """
        attach_tenant_context(self.request)
        active_site = getattr(self.request, 'active_site', None)
        if active_site is None:
            from rest_framework.exceptions import NotFound
            raise NotFound("Aucun site actif")
        return active_site


@extend_schema(request=SiteSwitchSerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def switch_site(request):
    """
    Switch to a different site.
    Endpoint: POST /api/v1/sites/switch/ (UC11)
    Access is validated against the user's site assignments.
    """
    serializer = SiteSwitchSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    site_code = serializer.validated_data['site_code']
    
    try:
        # Get the target site
        target_site = Site.objects.get(
            code=site_code,
            is_active=True
        )
        
        # Check if user has access to this site
        user_site = UserSiteAdapter.get_user_site(request.user, target_site)
        if user_site is None:
            return APIResponse.error(
                message="Vous n'avez pas accès à ce site",
                code="ACCESS_DENIED",
                status_code=403
            )
        
        # Log the site switch
        current_site = getattr(request, 'active_site', None)
        SiteSwitchLog.objects.create(
            user=request.user,
            from_site=current_site,
            to_site=target_site,
            ip_address=_get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        return APIResponse.success(
            data={
                'site_code': target_site.code,
                'site_name': target_site.name,
                'tenant_name': target_site.tenant.name,
                'message': f'Bascule vers le site {target_site.name}'
            },
            message=f'Bascule avec succes vers le site {target_site.name}'
        )
        
    except Site.DoesNotExist:
        return APIResponse.error(
            message="Site introuvable ou inactif",
            code="SITE_NOT_FOUND",
            status_code=404
        )


@extend_schema(request=ReasonSerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated, HasPermission('site.update')])
def block_site(request, site_id):
    """
    Bloquer un site avec motif.
    Endpoint: POST /api/v1/sites/{site_id}/block/
    """
    try:
        site = Site.objects.get(id=site_id)
        reason = request.data.get('reason', '')
        
        if not reason:
            return APIResponse.error(
                message="Le motif du blocage est requis",
                code="REASON_REQUIRED",
                status_code=400
            )
        
        site.is_blocked = True
        site.blocked_at = timezone.now()
        site.blocked_by = request.user
        site.block_reason = reason
        site.save()
        
        return APIResponse.success(
            data=SiteSerializer(site).data,
            message=f"Site {site.name} bloque avec succes"
        )
        
    except Site.DoesNotExist:
        return APIResponse.error(
            message="Site introuvable",
            code="SITE_NOT_FOUND",
            status_code=404
        )
    except Exception as e:
        return APIResponse.error(
            message="Erreur lors du blocage du site",
            code="BLOCK_ERROR",
            status_code=500
        )


@extend_schema(request=EmptySerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated, HasPermission('site.update')])
def unblock_site(request, site_id):
    """
    Debloquer un site.
    Endpoint: POST /api/v1/sites/{site_id}/unblock/
    """
    try:
        site = Site.objects.get(id=site_id)
        
        site.is_blocked = False
        site.blocked_at = None
        site.blocked_by = None
        site.block_reason = None
        site.save()
        
        return APIResponse.success(
            data=SiteSerializer(site).data,
            message=f"Site {site.name} debloque avec succes"
        )
        
    except Site.DoesNotExist:
        return APIResponse.error(
            message="Site introuvable",
            code="SITE_NOT_FOUND",
            status_code=404
        )
    except Exception as e:
        return APIResponse.error(
            message="Erreur lors du deblocage du site",
            code="UNBLOCK_ERROR",
            status_code=500
        )


@extend_schema(request=SiteCreateAdminSerializer, responses={201: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminUser])
def create_site(request):
    """
    Create a new site.
    Endpoint: POST /api/v1/sites/create/ (UC12)
    """
    serializer = SiteCreateAdminSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    try:
        with transaction.atomic():
            # Create the site
            site = serializer.save()
            
            # Assign the current user as admin of the new site
            UserSiteAdapter.create_user_site(
                user=request.user,
                site=site,
                role_name='SITE_ADMIN',
                assigned_by=request.user
            )
            
            return APIResponse.created(
                data=SiteSerializer(site).data,
                message=f"Site {site.name} cree avec succes"
            )
            
    except Exception as e:
        return APIResponse.error(
            message="Erreur lors de la creation du site",
            code="CREATION_ERROR",
            status_code=500
        )


@extend_schema(request=SiteCodeSerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def set_default_site(request):
    """
    Set a site as default for the current user.
    """
    site_code = request.data.get('site_code')
    
    if not site_code:
        return APIResponse.error(
            message="Code du site requis",
            code="SITE_CODE_REQUIRED",
            status_code=400
        )
    
    try:
        # Get the site
        site = Site.objects.get(
            code=site_code,
            is_active=True
        )
        
        # Check if user has access to this site
        user_site = UserSiteAdapter.get_user_site(request.user, site)
        if user_site is None:
            return APIResponse.error(
                message="Vous n'avez pas accès à ce site",
                code="ACCESS_DENIED",
                status_code=403
            )

        # Only one default site per user
        UserSiteAssignment.objects.filter(
            user=request.user,
            is_default=True,
        ).exclude(id=user_site.id).update(is_default=False)
        UserSiteAdapter.update_user_site(user_site, is_default=True)
        
        return APIResponse.success(
            data={'site_code': site.code, 'site_name': site.name},
            message=f"Site {site.name} defini comme site par defaut"
        )
        
    except Site.DoesNotExist:
        return APIResponse.error(
            message="Site introuvable",
            code="SITE_NOT_FOUND",
            status_code=404
        )


@extend_schema(responses={200: ApiEnvelopeSerializer})
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def site_statistics(request):
    """
    Get statistics for the active site.
    """
    attach_tenant_context(request)
    active_site = getattr(request, 'active_site', None)
    if active_site is None:
        return APIResponse.error(
            message="Aucun site actif",
            code="NO_ACTIVE_SITE",
            status_code=400
        )
    
    # Get basic site stats
    stats = {
        'site_info': {
            'code': active_site.code,
            'name': active_site.name,
            'type': active_site.site_type,
            'tenant': active_site.tenant.name
        },
        'users_count': UserSiteAdapter.get_users_count(active_site),
        'created_at': active_site.created_at,
        'last_updated': active_site.updated_at
    }
    
    return APIResponse.success(data=stats)


# VUE SUPPRIMEE - Deplacee vers administration
# @api_view(['POST'])
# @permission_classes([IsAdminUser])
# def assign_user_to_site(request):
#     """
#     Assign user to site.
#     """
#     # Cette fonctionnalite est maintenant geree par UserSiteAssignmentViewSet dans administration
#     pass


# VUE SUPPRIMEE - Deplacee vers administration
# @api_view(['DELETE'])
# @permission_classes([IsAdminUser])
# def remove_user_from_site(request, user_id, site_id):
#     """
#     Remove user from site.
#     """
#     # Cette fonctionnalite est maintenant geree par UserSiteAssignmentViewSet dans administration
#     pass


# VUE SUPPRIMEE - Deplacee vers administration
# @api_view(['POST'])
# @permission_classes([IsAdminUser])
# def set_default_site(request, user_id, site_id):
#     """
#     Set a site as default for a user.
#     """
#     # Cette fonctionnalite est maintenant geree par UserSiteAssignmentViewSet dans administration
#     pass


def _get_client_ip(request):
    """
    Get client IP address from request.
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


# Tenant management
@extend_schema(responses={200: TenantSerializer(many=True)})
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_tenants(request):
    """
    Get tenants visible to the connected user.
    """
    tenants = Tenant.objects.all()
    if not is_platform_operator(request.user):
        tenants = tenants.filter(id__in=assigned_tenant_ids(request.user))
    serializer = TenantSerializer(tenants, many=True)
    return APIResponse.success(data=serializer.data)

@extend_schema(request=TenantSerializer, responses={201: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_tenant(request):
    """
    Create a new tenant.
    """
    if not is_platform_operator(request.user):
        return APIResponse.error(
            message="Accès plateforme requis",
            code="ACCESS_DENIED",
            status_code=403,
        )
    serializer = TenantSerializer(data=request.data)
    if serializer.is_valid():
        tenant = serializer.save()
        return APIResponse.created(
            data=TenantSerializer(tenant).data,
            message="Tenant cree avec succes"
        )
    return APIResponse.error(
        message="Donnees invalides",
        code="INVALID_DATA",
        status_code=400
    )

@extend_schema(request=TenantSerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def update_tenant(request, tenant_id):
    """
    Update an existing tenant.
    """
    try:
        tenant = Tenant.objects.get(id=tenant_id)
    except Tenant.DoesNotExist:
        return APIResponse.not_found("Tenant non trouve")

    if not is_platform_operator(request.user) and not user_can_access_tenant(request.user, tenant):
        return APIResponse.error(
            message="Accès au tenant refusé",
            code="ACCESS_DENIED",
            status_code=403,
        )
    if not is_platform_operator(request.user):
        return APIResponse.error(
            message="Accès plateforme requis",
            code="ACCESS_DENIED",
            status_code=403,
        )
    
    serializer = TenantSerializer(tenant, data=request.data, partial=True)
    if serializer.is_valid():
        tenant = serializer.save()
        return APIResponse.success(
            data=TenantSerializer(tenant).data,
            message="Tenant mis a jour avec succes"
        )
    return APIResponse.error(
        message="Donnees invalides",
        code="INVALID_DATA",
        status_code=400
    )

@extend_schema(request=EmptySerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_tenant(request, tenant_id):
    """
    Delete a tenant.
    """
    try:
        tenant = Tenant.objects.get(id=tenant_id)
    except Tenant.DoesNotExist:
        return APIResponse.not_found("Tenant non trouve")

    if not is_platform_operator(request.user):
        return APIResponse.error(
            message="Accès plateforme requis",
            code="ACCESS_DENIED",
            status_code=403,
        )
    
    tenant.delete()
    return APIResponse.deleted("Tenant supprime avec succes")

@extend_schema(request=ReasonSerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def block_tenant(request, tenant_id):
    """
    Bloquer un tenant avec motif.
    Endpoint: POST /api/v1/sites/tenants/{tenant_id}/block/
    """
    try:
        tenant = Tenant.objects.get(id=tenant_id)
        if not is_platform_operator(request.user):
            return APIResponse.error(
                message="Accès plateforme requis",
                code="ACCESS_DENIED",
                status_code=403,
            )
        reason = request.data.get('reason', '')
        
        if not reason:
            return APIResponse.error(
                message="Le motif du blocage est requis",
                code="REASON_REQUIRED",
                status_code=400
            )
        
        tenant.is_blocked = True
        tenant.blocked_at = timezone.now()
        tenant.blocked_by = request.user
        tenant.block_reason = reason
        tenant.save()
        
        return APIResponse.success(
            data=TenantSerializer(tenant).data,
            message=f"Tenant {tenant.name} bloque avec succes"
        )
        
    except Tenant.DoesNotExist:
        return APIResponse.error(
            message="Tenant introuvable",
            code="TENANT_NOT_FOUND",
            status_code=404
        )
    except Exception as e:
        return APIResponse.error(
            message="Erreur lors du blocage du tenant",
            code="BLOCK_ERROR",
            status_code=500
        )


@extend_schema(request=EmptySerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated, HasPermission('tenant.update')])
def unblock_tenant(request, tenant_id):
    """
    Debloquer un tenant.
    Endpoint: POST /api/v1/sites/tenants/{tenant_id}/unblock/
    """
    try:
        tenant = Tenant.objects.get(id=tenant_id)
        if not is_platform_operator(request.user):
            return APIResponse.error(
                message="Accès plateforme requis",
                code="ACCESS_DENIED",
                status_code=403,
            )
        
        tenant.is_blocked = False
        tenant.blocked_at = None
        tenant.blocked_by = None
        tenant.block_reason = None
        tenant.save()
        
        return APIResponse.success(
            data=TenantSerializer(tenant).data,
            message=f"Tenant {tenant.name} debloque avec succes"
        )
        
    except Tenant.DoesNotExist:
        return APIResponse.error(
            message="Tenant introuvable",
            code="TENANT_NOT_FOUND",
            status_code=404
        )
    except Exception as e:
        return APIResponse.error(
            message="Erreur lors du deblocage du tenant",
            code="UNBLOCK_ERROR",
            status_code=500
        )
