"""
Serializers for sitesmgmt app.
"""
from rest_framework import serializers
from django.conf import settings
from .models import Site, Tenant, SiteSwitchLog


class TenantSerializer(serializers.ModelSerializer):
    """
    Serializer for Tenant model.
    """
    blocked_by_name = serializers.CharField(source='blocked_by.full_name', read_only=True)
    
    class Meta:
        model = Tenant
        fields = [
            'id', 'name', 'code', 'is_active', 'is_blocked', 'blocked_at',
            'blocked_by', 'blocked_by_name', 'block_reason', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'blocked_at', 'blocked_by', 'blocked_by_name']
        ref_name = 'SitesmgmtTenant'


class SiteSerializer(serializers.ModelSerializer):
    """
    Serializer for Site model.
    """
    tenant = TenantSerializer(read_only=True)
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    blocked_by_name = serializers.CharField(source='blocked_by.full_name', read_only=True)
    
    class Meta:
        model = Site
        fields = [
            'id', 'name', 'code', 'site_type', 'timezone', 'is_active', 'is_blocked',
            'address', 'contact_phone', 'contact_email', 'params_pont',
            'params_reseau', 'created_at', 'updated_at', 'tenant', 'tenant_name',
            'blocked_at', 'blocked_by', 'blocked_by_name', 'block_reason'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'blocked_at', 'blocked_by', 'blocked_by_name']


class SiteCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating sites.
    """
    
    class Meta:
        model = Site
        fields = [
            'name', 'code', 'site_type', 'timezone', 'address',
            'contact_phone', 'contact_email', 'params_pont', 'params_reseau',
            'tenant'
        ]
    
    def validate_code(self, value):
        """
        Validate that site code is unique.
        """
        if Site.objects.filter(code=value).exists():
            raise serializers.ValidationError("Ce code de site existe deja.")
        return value


class SiteCreateAdminSerializer(serializers.ModelSerializer):
    """
    Serializer for admin site creation with tenant.
    """
    tenant_code = serializers.CharField(write_only=True)
    
    class Meta:
        model = Site
        fields = [
            'name', 'code', 'site_type', 'timezone', 'address',
            'contact_phone', 'contact_email', 'params_pont', 'params_reseau',
            'tenant_code'
        ]
    
    def validate_code(self, value):
        """
        Validate that site code is unique.
        """
        if Site.objects.filter(code=value).exists():
            raise serializers.ValidationError("Ce code de site existe deja.")
        return value
    
    def validate_tenant_code(self, value):
        """
        Validate that tenant exists.
        """
        try:
            Tenant.objects.get(code=value, is_active=True)
        except Tenant.DoesNotExist:
            raise serializers.ValidationError("Tenant introuvable ou inactif.")
        return value
    
    def create(self, validated_data):
        """
        Create site with tenant.
        """
        tenant_code = validated_data.pop('tenant_code')
        tenant = Tenant.objects.get(code=tenant_code)
        
        site = Site.objects.create(tenant=tenant, **validated_data)
        return site




class MySitesSerializer(serializers.Serializer):
    """
    Serializer for user's accessible sites using UserSiteAdapter.
    """
    id = serializers.IntegerField(read_only=True)
    site = SiteSerializer(read_only=True)
    role_on_site = serializers.CharField(read_only=True)
    role_display = serializers.CharField(read_only=True)
    is_default = serializers.BooleanField(read_only=True)
    assigned_at = serializers.DateTimeField(read_only=True)
    tenant_name = serializers.CharField(source='site.tenant.name', read_only=True)
    tenant_code = serializers.CharField(source='site.tenant.code', read_only=True)
    
    def to_representation(self, instance):
        """
        Convert UserSiteAdapter object to dictionary.
        """
        return {
            'id': instance.id,
            'site': {
                'id': instance.site.id,
                'name': instance.site.name,
                'code': instance.site.code,
                'site_type': instance.site.site_type,
                'address': instance.site.address,
                'is_active': instance.site.is_active,
                'tenant': {
                    'id': instance.site.tenant.id,
                    'name': instance.site.tenant.name,
                    'code': instance.site.tenant.code,
                }
            },
            'role_on_site': instance.role_on_site,
            'role_display': instance.role_on_site,  # Pas de méthode get_role_on_site_display sur l'objet dynamique
            'is_default': instance.is_default,
            'assigned_at': instance.assigned_at,
            'tenant_name': instance.site.tenant.name,
            'tenant_code': instance.site.tenant.code,
        }


class SiteAssignmentSerializer(serializers.Serializer):
    """
    Serializer for assigning users to sites.
    """
    user_id = serializers.IntegerField()
    site_id = serializers.IntegerField()
    role_on_site = serializers.ChoiceField(choices=[
        ('USER', 'Utilisateur'),
        ('ADMIN', 'Administrateur'),
        ('MANAGER', 'Gestionnaire'),
        ('SUPERVISOR', 'Superviseur'),
        ('QUALITY_AGENT', 'Agent qualite'),
        ('OPERATOR', 'Operateur'),
    ])
    is_default = serializers.BooleanField(default=False, help_text='Definir comme site par defaut pour l\'utilisateur')
    
    def validate_user_id(self, value):
        """
        Validate that user exists.
        """
        from django.contrib.auth import get_user_model
        User = get_user_model()
        try:
            User.objects.get(id=value)
        except User.DoesNotExist:
            raise serializers.ValidationError("Utilisateur introuvable.")
        return value
    
    def validate_site_id(self, value):
        """
        Validate that site exists.
        """
        try:
            Site.objects.get(id=value)
        except Site.DoesNotExist:
            raise serializers.ValidationError("Site introuvable.")
        return value


class SiteSwitchSerializer(serializers.Serializer):
    """
    Serializer for switching sites (UC11).
    """
    site_code = serializers.CharField(max_length=10)
    
    def validate_site_code(self, value):
        """
        Validate that site code is not empty.
        """
        if not value or not value.strip():
            raise serializers.ValidationError("Le code du site est requis.")
        return value.strip()


class SiteSwitchLogSerializer(serializers.ModelSerializer):
    """
    Serializer for site switch logs.
    """
    user_username = serializers.CharField(source='user.username', read_only=True)
    from_site_code = serializers.CharField(source='from_site.code', read_only=True)
    to_site_code = serializers.CharField(source='to_site.code', read_only=True)
    
    class Meta:
        model = SiteSwitchLog
        fields = [
            'id', 'user', 'user_username', 'from_site', 'from_site_code',
            'to_site', 'to_site_code', 'timestamp', 'ip_address', 'user_agent'
        ]
        read_only_fields = ['id', 'timestamp']


class SiteStatisticsSerializer(serializers.Serializer):
    """
    Serializer for site statistics.
    """
    site_info = serializers.DictField()
    users_count = serializers.IntegerField()
    created_at = serializers.DateTimeField()
    last_updated = serializers.DateTimeField()
