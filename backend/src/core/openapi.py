"""Extensions OpenAPI et serializers de documentation PESACORE."""
from drf_spectacular.extensions import OpenApiAuthenticationExtension
from drf_spectacular.openapi import AutoSchema
from rest_framework import serializers


class PesacoreAutoSchema(AutoSchema):
    """Identifiants d'opération stables pour les alias d'URL conservés."""

    def get_operation_id(self) -> str:
        operation_id = super().get_operation_id()
        path = getattr(self, 'path', '') or ''
        normalized = path.rstrip('/') or '/'
        if normalized == '/health':
            return 'health_root_retrieve'
        segments = [part for part in path.strip('/').split('/') if part and not part.startswith('{')]
        last_segment = segments[-1] if segments else ''
        if '-' in last_segment:
            return f'{operation_id}_hyphen'
        return operation_id


class TenantJWTAuthenticationExtension(OpenApiAuthenticationExtension):
    """Déclare l'authentification JWT tenant-aware dans le schéma OpenAPI."""

    target_class = 'core.authentication.TenantJWTAuthentication'
    name = 'Bearer'

    def get_security_definition(self, auto_schema):
        return {
            'type': 'http',
            'scheme': 'bearer',
            'bearerFormat': 'JWT',
        }


class ApiEnvelopeSerializer(serializers.Serializer):
    """Enveloppe standard success/message/data utilisée par plusieurs vues."""

    success = serializers.BooleanField()
    message = serializers.CharField()
    data = serializers.JSONField(required=False, allow_null=True)
    errors = serializers.JSONField(required=False)
    code = serializers.CharField(required=False)


class HealthCheckSerializer(serializers.Serializer):
    status = serializers.CharField()
    service = serializers.CharField(required=False)
    version = serializers.CharField(required=False)
    message = serializers.CharField(required=False)
    timestamp = serializers.CharField(required=False)


class CorsTestSerializer(serializers.Serializer):
    message = serializers.CharField(required=False)
    method = serializers.CharField(required=False)
    origin = serializers.CharField(required=False)
    headers = serializers.JSONField(required=False)
    cors_working = serializers.BooleanField(required=False)
    detail = serializers.CharField(required=False)


class RefreshTokenRequestSerializer(serializers.Serializer):
    refresh = serializers.CharField()


class LogoutRequestSerializer(serializers.Serializer):
    refresh_token = serializers.CharField()


class TotpCodeSerializer(serializers.Serializer):
    code = serializers.CharField()


class SiteCodeSerializer(serializers.Serializer):
    site_code = serializers.CharField()


class ReasonSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, allow_blank=True)


class EmptySerializer(serializers.Serializer):
    """Serializer vide pour les actions sans corps métier spécifique."""


class PublicFormResponseSerializer(serializers.Serializer):
    reference = serializers.CharField()
    status = serializers.CharField()
    message = serializers.CharField()


class VillesResponseSerializer(serializers.Serializer):
    success = serializers.BooleanField()
    message = serializers.CharField()
    villes = serializers.ListField(child=serializers.DictField(), required=False)
    total = serializers.IntegerField(required=False)
    regions = serializers.ListField(child=serializers.CharField(), required=False)
    types = serializers.ListField(child=serializers.CharField(), required=False)
    stats = serializers.DictField(required=False)


class TraceabilityDashboardSerializer(serializers.Serializer):
    lots = serializers.DictField()
    stocks_lot = serializers.DictField()
    transferts = serializers.DictField(required=False)
    ventes = serializers.DictField(required=False)


class StockReportSerializer(serializers.Serializer):
    success = serializers.BooleanField(required=False)
    message = serializers.CharField(required=False)
    data = serializers.JSONField(required=False)
    results = serializers.JSONField(required=False)


class WorkflowActionResponseSerializer(serializers.Serializer):
    success = serializers.BooleanField(required=False)
    message = serializers.CharField(required=False)
    data = serializers.JSONField(required=False)
    results = serializers.JSONField(required=False)
    count = serializers.IntegerField(required=False)


class PlatformEnvelopeSerializer(serializers.Serializer):
    success = serializers.BooleanField()
    message = serializers.CharField()
    data = serializers.JSONField(required=False, allow_null=True)
    errors = serializers.JSONField(required=False)
    code = serializers.CharField(required=False)


def swagger_fake_queryset(view, queryset):
    """Retourne un queryset vide pendant la génération OpenAPI."""
    if getattr(view, 'swagger_fake_view', False):
        if hasattr(queryset, 'none'):
            return queryset.none()
        model = getattr(queryset, 'model', None)
        if model is not None:
            return model.objects.none()
        return queryset
    return None
