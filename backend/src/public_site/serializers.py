from rest_framework import serializers
from .models import AccessRequest


class AccessRequestCreateSerializer(serializers.ModelSerializer):
    """Création publique d'une demande d'accès / présentation."""

    website_url = serializers.CharField(required=False, allow_blank=True, write_only=True)
    website = serializers.URLField(required=False, allow_blank=True)
    company_size = serializers.CharField(required=False, allow_blank=True, max_length=40)
    sites_count = serializers.CharField(required=False, allow_blank=True, max_length=40)
    activities = serializers.ListField(
        child=serializers.CharField(max_length=40),
        allow_empty=False,
        min_length=1,
    )

    class Meta:
        model = AccessRequest
        fields = [
            'first_name',
            'last_name',
            'job_title',
            'email',
            'phone',
            'country',
            'company_name',
            'industry',
            'website',
            'company_location',
            'company_size',
            'request_type',
            'activities',
            'sites_count',
            'need_description',
            'privacy_accepted',
            'website_url',
        ]

    def validate_privacy_accepted(self, value):
        if not value:
            raise serializers.ValidationError('Le consentement est obligatoire.')
        return value

    def validate_request_type(self, value):
        allowed = {
            AccessRequest.RequestType.PRESENTATION,
            AccessRequest.RequestType.ACCESS,
            AccessRequest.RequestType.DIGITALIZATION,
            AccessRequest.RequestType.COMMERCIAL,
        }
        if value not in allowed:
            raise serializers.ValidationError('Type de demande invalide.')
        return value

    def validate(self, attrs):
        # Honeypot: si rempli, on ignore silencieusement côté vue
        attrs.pop('website_url', None)
        required = [
            'first_name',
            'last_name',
            'job_title',
            'email',
            'phone',
            'country',
            'company_name',
            'industry',
            'company_location',
            'need_description',
        ]
        for field in required:
            if not str(attrs.get(field) or '').strip():
                raise serializers.ValidationError({field: 'Ce champ est obligatoire.'})
        return attrs


class ContactCreateSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=120)
    last_name = serializers.CharField(max_length=120)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=60, required=False, allow_blank=True)
    subject = serializers.CharField(max_length=255)
    message = serializers.CharField()
    privacy_accepted = serializers.BooleanField()
    website_url = serializers.CharField(required=False, allow_blank=True)

    def validate_privacy_accepted(self, value):
        if not value:
            raise serializers.ValidationError('Le consentement est obligatoire.')
        return value


class AccessRequestAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccessRequest
        fields = [
            'id',
            'reference',
            'status',
            'request_type',
            'first_name',
            'last_name',
            'job_title',
            'email',
            'phone',
            'country',
            'company_name',
            'industry',
            'website',
            'company_location',
            'company_size',
            'activities',
            'sites_count',
            'need_description',
            'subject',
            'privacy_accepted',
            'privacy_accepted_at',
            'source_ip',
            'internal_notes',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'reference',
            'created_at',
            'updated_at',
            'privacy_accepted',
            'privacy_accepted_at',
            'source_ip',
        ]
