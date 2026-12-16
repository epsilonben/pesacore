"""
Mixins for multi-tenant functionality.
"""
import logging
from django.db import models

from core.openapi import swagger_fake_queryset
from core.tenant_context import resolve_and_attach_tenant_context, scope_queryset

logger = logging.getLogger(__name__)


class TenantScopedMixin:
    """
    Mixin pour filtrer automatiquement par tenant et site.
    Fail-closed : un objet hors affectation n'est jamais renvoyé.
    """

    tenant_field = 'tenant'
    site_field = 'site'

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        django_request = getattr(request, '_request', request)
        if getattr(django_request, 'active_site', None) is None and getattr(django_request, 'active_tenant', None) is None:
            resolve_and_attach_tenant_context(django_request)
        request.active_tenant = getattr(django_request, 'active_tenant', None)
        request.active_site = getattr(django_request, 'active_site', None)
        request.active_tenant_id = getattr(django_request, 'active_tenant_id', None)
        request.active_site_id = getattr(django_request, 'active_site_id', None)
        request.tenant_context_denied = getattr(django_request, 'tenant_context_denied', False)

    def get_queryset(self):
        queryset = super().get_queryset()
        fake = swagger_fake_queryset(self, queryset)
        if fake is not None:
            return fake
        return scope_queryset(
            queryset,
            self.request,
            tenant_field=self.tenant_field,
            site_field=self.site_field,
        )

    def perform_create(self, serializer):
        extra_data = {}
        model = serializer.Meta.model
        request = self.request
        django_request = getattr(request, '_request', request)

        if getattr(django_request, 'active_tenant', None) is None:
            resolve_and_attach_tenant_context(django_request)

        if hasattr(model, 'tenant') and getattr(django_request, 'active_tenant', None):
            extra_data['tenant'] = django_request.active_tenant
        if hasattr(model, 'site') and getattr(django_request, 'active_site', None):
            extra_data['site'] = django_request.active_site
        if hasattr(model, 'created_by') and request.user.is_authenticated:
            extra_data['created_by'] = request.user

        serializer.save(**extra_data)
        logger.debug('Created object with tenant/site context: %s', extra_data)


class TenantAwareModelMixin(models.Model):
    """
    Mixin pour les modèles qui doivent être conscients du tenant/site.
    """

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
