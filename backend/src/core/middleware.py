"""
Middleware pour la gestion du contexte multi-tenant.
"""
from django.utils.deprecation import MiddlewareMixin
from core.tenant_context import resolve_and_attach_tenant_context
import logging

logger = logging.getLogger(__name__)

PUBLIC_PREFIXES = (
    '/health/',
    '/api/health/',
    '/api/cors-test/',
    '/api/v1/auth/login/',
    '/api/v1/auth/token/refresh/',
    '/api/v1/auth/verify-two-factor/',
    '/api/v1/auth/resend-verification-code/',
    '/api/v1/public/',
    '/admin/',
    '/static/',
    '/media/',
)


class ActiveSiteMiddleware(MiddlewareMixin):
    """
    Résout le tenant et le site actifs après authentification JWT/session.
    Les identifiants transmis par le client sont validés contre les affectations.
    """

    def process_request(self, request):
        request.active_tenant_id = None
        request.active_site_id = None
        request.active_tenant = None
        request.active_site = None
        request.tenant_context_denied = False

        path = request.path or ''
        if any(path.startswith(prefix) for prefix in PUBLIC_PREFIXES):
            return None

        resolve_and_attach_tenant_context(request)
        return None

    def process_response(self, request, response):
        if hasattr(request, 'active_tenant_id') and request.active_tenant_id:
            response['X-Active-Tenant-ID'] = str(request.active_tenant_id)
        if hasattr(request, 'active_site_id') and request.active_site_id:
            response['X-Active-Site-ID'] = str(request.active_site_id)
        return response
