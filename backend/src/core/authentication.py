"""Authentification JWT qui attache ensuite le contexte tenant/site validé."""
from rest_framework_simplejwt.authentication import JWTAuthentication

from core.tenant_context import resolve_and_attach_tenant_context


class TenantJWTAuthentication(JWTAuthentication):
    def authenticate(self, request):
        result = super().authenticate(request)
        if result is not None:
            user, token = result
            django_request = getattr(request, '_request', request)
            django_request.user = user
            resolve_and_attach_tenant_context(django_request)
            request.active_tenant = getattr(django_request, 'active_tenant', None)
            request.active_site = getattr(django_request, 'active_site', None)
            request.active_tenant_id = getattr(django_request, 'active_tenant_id', None)
            request.active_site_id = getattr(django_request, 'active_site_id', None)
            request.tenant_context_denied = getattr(django_request, 'tenant_context_denied', False)
        return result
