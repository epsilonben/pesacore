"""
Middleware pour la gestion du contexte multi-tenant.
"""
from django.utils.deprecation import MiddlewareMixin
from django.http import JsonResponse
from django.contrib.auth import get_user_model
from sitesmgmt.models import Tenant, Site
from sitesmgmt.models import UserSiteAssignment
import logging

logger = logging.getLogger(__name__)
User = get_user_model()


class ActiveSiteMiddleware(MiddlewareMixin):
    """
    Middleware pour résoudre le tenant et site actifs à partir de la requête.
    """
    
    def process_request(self, request):
        """
        Résout le tenant et site actifs pour cette requête.
        """
        # Initialiser les attributs de contexte
        request.active_tenant_id = None
        request.active_site_id = None
        request.active_tenant = None
        request.active_site = None

        tenant_id = request.META.get('HTTP_X_TENANT_ID')
        site_id = request.META.get('HTTP_X_SITE_ID')
        active_site_code = request.META.get('HTTP_X_ACTIVE_SITE')

        # Resolve by site code (X-Active-Site). Done before auth checks because
        # DRF force_authenticate / JWT runs after Django middleware.
        if active_site_code and not site_id:
            try:
                site = Site.objects.select_related('tenant').get(
                    code=active_site_code,
                    is_active=True,
                )
                request.active_tenant_id = site.tenant_id
                request.active_site_id = site.id
                request.active_tenant = site.tenant
                request.active_site = site
                return None
            except Site.DoesNotExist:
                logger.warning("Site code %s introuvable", active_site_code)
        
        # Si l'utilisateur n'est pas authentifié, on ne peut pas résoudre davantage
        if not request.user.is_authenticated:
            return None
        
        # Si les headers ne sont pas présents, essayer de les récupérer depuis les paramètres de requête
        if not tenant_id:
            tenant_id = request.GET.get('tenant_id')
        if not site_id:
            site_id = request.GET.get('site_id')
        
        # Si toujours pas de tenant/site, essayer de récupérer le premier tenant/site de l'utilisateur
        if not tenant_id or not site_id:
            try:
                user_site_assignment = UserSiteAssignment.objects.filter(user=request.user, is_active=True).first()
                if user_site_assignment:
                    tenant_id = tenant_id or user_site_assignment.site.tenant_id
                    site_id = site_id or user_site_assignment.site_id
            except Exception as e:
                logger.warning(f"Erreur lors de la récupération du contexte tenant/site: {e}")
        
        # Valider et récupérer les objets tenant et site
        if tenant_id and site_id:
            try:
                tenant = Tenant.objects.get(id=tenant_id)
                site = Site.objects.get(id=site_id, tenant=tenant)
                
                # Vérifier que l'utilisateur a accès à ce tenant/site
                if UserSiteAssignment.objects.filter(user=request.user, site=site, is_active=True).exists():
                    request.active_tenant_id = tenant_id
                    request.active_site_id = site_id
                    request.active_tenant = tenant
                    request.active_site = site
                else:
                    logger.warning(f"Utilisateur {request.user.id} n'a pas accès au tenant {tenant_id} et site {site_id}")
                    
            except (Tenant.DoesNotExist, Site.DoesNotExist) as e:
                logger.warning(f"Tenant {tenant_id} ou Site {site_id} n'existe pas: {e}")
            except Exception as e:
                logger.error(f"Erreur lors de la validation du contexte tenant/site: {e}")
        
        return None
    
    def process_response(self, request, response):
        """
        Ajouter les informations de contexte dans la réponse si nécessaire.
        """
        # Ajouter les headers de contexte dans la réponse pour le frontend
        if hasattr(request, 'active_tenant_id') and request.active_tenant_id:
            response['X-Active-Tenant-ID'] = str(request.active_tenant_id)
        if hasattr(request, 'active_site_id') and request.active_site_id:
            response['X-Active-Site-ID'] = str(request.active_site_id)
            
        return response
