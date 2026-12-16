"""
Serializers pour la gestion de la plateforme multi-tenant.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model

from sitesmgmt.models import Tenant, Site

User = get_user_model()
from .models import PlatformRole, TenantInvitation, PlatformAuditLog, PlatformConfiguration, TenantUser


class PlatformRoleSerializer(serializers.ModelSerializer):
    """Serializer pour les rôles de plateforme."""
    
    class Meta:
        model = PlatformRole
        fields = [
            'id', 'name', 'display_name', 'description', 'role_type',
            'level', 'is_system_role', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class TenantSerializer(serializers.ModelSerializer):
    """Serializer pour les tenants."""
    
    sites_count = serializers.SerializerMethodField()
    users_count = serializers.SerializerMethodField()
    admin_info = serializers.SerializerMethodField()
    sites_info = serializers.SerializerMethodField()
    users_info = serializers.SerializerMethodField()
    
    class Meta:
        model = Tenant
        fields = [
            'id', 'name', 'code', 'is_active', 'is_blocked',
            'created_at', 'updated_at', 'sites_count', 'users_count',
            'admin_info', 'sites_info', 'users_info'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
        ref_name = 'PlatformTenant'
    
    def get_sites_count(self, obj) -> int:
        """Compter le nombre de sites actifs du tenant."""
        return obj.sites.filter(is_active=True).count()
    
    def get_users_count(self, obj) -> int:
        """Compter le nombre d'utilisateurs actifs du tenant."""
        from sitesmgmt.models import UserSiteAssignment
        return UserSiteAssignment.objects.filter(
            site__tenant=obj,
            is_active=True
        ).values_list('user', flat=True).distinct().count()
    
    def get_admin_info(self, obj) -> dict | None:
        """Récupérer les informations de l'admin du tenant."""
        from sitesmgmt.models import UserSiteAssignment
        from accounts.models import Role
        
        # Chercher l'utilisateur avec le rôle TENANT_OWNER sur un site de ce tenant
        admin_assignment = UserSiteAssignment.objects.filter(
            site__tenant=obj,
            role__name='TENANT_OWNER',
            is_active=True,
            is_default=True
        ).select_related('user', 'site').first()
        
        if admin_assignment:
            return {
                'id': admin_assignment.user.id,
                'username': admin_assignment.user.username,
                'email': admin_assignment.user.email,
                'first_name': admin_assignment.user.first_name,
                'last_name': admin_assignment.user.last_name,
                'is_active': admin_assignment.user.is_active,
                'site_name': admin_assignment.site.name,
                'site_code': admin_assignment.site.code
            }
        return None
    
    def get_sites_info(self, obj) -> list[dict]:
        """Récupérer les informations des sites du tenant."""
        sites = obj.sites.filter(is_active=True).order_by('name')
        return [
            {
                'id': site.id,
                'name': site.name,
                'code': site.code,
                'site_type': site.site_type,
                'address': site.address,
                'contact_email': site.contact_email,
                'contact_phone': site.contact_phone,
                'created_at': site.created_at
            }
            for site in sites
        ]
    
    def get_users_info(self, obj) -> list[dict]:
        """Récupérer les informations de tous les utilisateurs du tenant."""
        from sitesmgmt.models import UserSiteAssignment
        from accounts.models import Role
        
        # Récupérer tous les utilisateurs actifs du tenant avec leurs rôles
        user_assignments = UserSiteAssignment.objects.filter(
            site__tenant=obj,
            is_active=True
        ).select_related('user', 'role', 'site').order_by('user__username')
        
        users_data = {}
        for assignment in user_assignments:
            user_id = assignment.user.id
            if user_id not in users_data:
                users_data[user_id] = {
                    'id': assignment.user.id,
                    'username': assignment.user.username,
                    'email': assignment.user.email,
                    'first_name': assignment.user.first_name,
                    'last_name': assignment.user.last_name,
                    'is_active': assignment.user.is_active,
                    'roles': [],
                    'sites': []
                }
            
            # Ajouter le rôle
            users_data[user_id]['roles'].append({
                'id': assignment.role.id,
                'name': assignment.role.name,
                'display_name': assignment.role.name,  # accounts.Role n'a pas de display_name, utiliser name
                'site_name': assignment.site.name,
                'site_code': assignment.site.code,
                'is_default': assignment.is_default
            })
            
            # Ajouter le site (éviter les doublons)
            site_info = {
                'id': assignment.site.id,
                'name': assignment.site.name,
                'code': assignment.site.code
            }
            if site_info not in users_data[user_id]['sites']:
                users_data[user_id]['sites'].append(site_info)
        
        return list(users_data.values())


class TenantUpdateSerializer(serializers.ModelSerializer):
    """Serializer pour la mise à jour des tenants."""
    
    class Meta:
        model = Tenant
        fields = [
            'name', 'code', 'description', 'contact_email', 
            'contact_phone', 'address'
        ]
    
    def validate_code(self, value):
        """Valider l'unicité du code tenant."""
        if self.instance:
            # Pour la mise à jour, exclure l'instance actuelle
            if Tenant.objects.filter(code=value).exclude(id=self.instance.id).exists():
                raise serializers.ValidationError("Un tenant avec ce code existe déjà.")
        else:
            # Pour la création
            if Tenant.objects.filter(code=value).exists():
                raise serializers.ValidationError("Un tenant avec ce code existe déjà.")
        return value.upper()


class TenantDetailSerializer(TenantSerializer):
    """Serializer détaillé pour les tenants."""
    
    sites = serializers.SerializerMethodField()
    recent_logs = serializers.SerializerMethodField()
    
    class Meta(TenantSerializer.Meta):
        fields = TenantSerializer.Meta.fields + ['sites', 'recent_logs']
        ref_name = 'PlatformTenantDetail'
    
    def get_sites(self, obj) -> list:
        """Récupérer les sites du tenant."""
        from sitesmgmt.serializers import SiteSerializer
        sites = obj.sites.filter(is_active=True).order_by('name')
        return SiteSerializer(sites, many=True).data
    
    def get_recent_logs(self, obj) -> list[dict]:
        """Récupérer les logs récents du tenant."""
        from .models import TenantCreationLog
        logs = TenantCreationLog.objects.filter(
            tenant=obj
        ).order_by('-timestamp')[:5]
        
        return [
            {
                'action': log.action,
                'details': log.details,
                'timestamp': log.timestamp,
                'created_by': log.created_by.username if log.created_by else None
            }
            for log in logs
        ]


class TenantCreateSerializer(serializers.Serializer):
    """Serializer pour la création de tenant avec admin."""
    
    tenant = serializers.DictField()
    admin = serializers.DictField()
    default_site = serializers.DictField()
    
    def validate_tenant(self, value):
        """Valider les données du tenant."""
        required_fields = ['name', 'code']
        for field in required_fields:
            if field not in value:
                raise serializers.ValidationError(f"Le champ '{field}' est requis")
        
        # Vérifier l'unicité du code
        if Tenant.objects.filter(code=value['code']).exists():
            raise serializers.ValidationError("Un tenant avec ce code existe déjà")
        
        return value
    
    def validate_admin(self, value):
        """Valider les données de l'admin."""
        required_fields = ['username', 'email', 'first_name', 'last_name']
        for field in required_fields:
            if field not in value:
                raise serializers.ValidationError(f"Le champ '{field}' est requis")
        
        # Vérifier l'unicité du username et email
        if User.objects.filter(username=value['username']).exists():
            raise serializers.ValidationError("Un utilisateur avec ce nom d'utilisateur existe déjà")
        
        if User.objects.filter(email=value['email']).exists():
            raise serializers.ValidationError("Un utilisateur avec cet email existe déjà")
        
        return value
    
    def validate_default_site(self, value):
        """Valider les données du site par défaut."""
        required_fields = ['name', 'code']
        for field in required_fields:
            if field not in value:
                raise serializers.ValidationError(f"Le champ '{field}' est requis")
        
        # Vérifier l'unicité du code de site
        if Site.objects.filter(code=value['code']).exists():
            raise serializers.ValidationError("Un site avec ce code existe déjà")
        
        return value


class TenantInvitationSerializer(serializers.ModelSerializer):
    """Serializer pour les invitations de tenant."""
    
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    tenant_code = serializers.CharField(source='tenant.code', read_only=True)
    role_name = serializers.CharField(source='role.display_name', read_only=True)
    site_name = serializers.CharField(source='site.name', read_only=True)
    site_code = serializers.CharField(source='site.code', read_only=True)
    invited_by_name = serializers.CharField(source='invited_by.username', read_only=True)
    accepted_by_name = serializers.CharField(source='accepted_by.username', read_only=True)
    is_expired = serializers.SerializerMethodField()
    
    class Meta:
        model = TenantInvitation
        fields = [
            'id', 'email', 'first_name', 'last_name', 'tenant', 'tenant_name', 'tenant_code',
            'role', 'role_name', 'site', 'site_name', 'site_code',
            'invited_by', 'invited_by_name', 'token', 'expires_at', 'status',
            'accepted_at', 'accepted_by', 'accepted_by_name', 'is_expired',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'token', 'status', 'accepted_at', 'accepted_by',
            'created_at', 'updated_at'
        ]
    
    def get_is_expired(self, obj) -> bool:
        """Vérifier si l'invitation a expiré."""
        return obj.is_expired()


class TenantInvitationCreateSerializer(serializers.Serializer):
    """Serializer pour la création d'invitation."""
    
    tenant_id = serializers.IntegerField()
    email = serializers.EmailField()
    first_name = serializers.CharField(max_length=100, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=100, required=False, allow_blank=True)
    role = serializers.CharField(max_length=100)
    site_id = serializers.IntegerField(required=False, allow_null=True)
    
    def validate_tenant_id(self, value):
        """Valider que le tenant existe."""
        try:
            Tenant.objects.get(id=value, is_active=True)
        except Tenant.DoesNotExist:
            raise serializers.ValidationError("Tenant non trouvé ou inactif")
        return value
    
    def validate_role(self, value):
        """Valider que le rôle existe."""
        try:
            PlatformRole.objects.get(name=value, is_active=True)
        except PlatformRole.DoesNotExist:
            raise serializers.ValidationError("Rôle non trouvé ou inactif")
        return value
    
    def validate_site_id(self, value):
        """Valider que le site existe et appartient au tenant."""
        if value is None:
            return value
        
        tenant_id = self.initial_data.get('tenant_id')
        if tenant_id:
            try:
                Site.objects.get(id=value, tenant_id=tenant_id, is_active=True)
            except Site.DoesNotExist:
                raise serializers.ValidationError("Site non trouvé ou n'appartient pas au tenant")
        return value


class PlatformAuditLogSerializer(serializers.ModelSerializer):
    """Serializer pour les logs d'audit de la plateforme."""
    
    user_name = serializers.CharField(source='user.username', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = PlatformAuditLog
        fields = [
            'id', 'user', 'user_name', 'user_email', 'action',
            'resource_type', 'resource_id', 'resource_name',
            'details', 'ip_address', 'user_agent', 'timestamp'
        ]
        read_only_fields = ['id', 'timestamp']


class PlatformConfigurationSerializer(serializers.ModelSerializer):
    """Serializer pour les configurations de la plateforme."""
    
    updated_by_name = serializers.CharField(source='updated_by.username', read_only=True)
    
    class Meta:
        model = PlatformConfiguration
        fields = [
            'id', 'key', 'value', 'description', 'is_active',
            'created_at', 'updated_at', 'updated_by', 'updated_by_name'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class TenantStatisticsSerializer(serializers.Serializer):
    """Serializer pour les statistiques de tenant."""
    
    tenant_id = serializers.IntegerField()
    tenant_name = serializers.CharField()
    tenant_code = serializers.CharField()
    is_active = serializers.BooleanField()
    sites_count = serializers.IntegerField()
    users_count = serializers.IntegerField()
    created_at = serializers.DateTimeField()
    last_updated = serializers.DateTimeField()


class PlatformStatisticsSerializer(serializers.Serializer):
    """Serializer pour les statistiques de la plateforme."""
    
    total_tenants = serializers.IntegerField()
    active_tenants = serializers.IntegerField()
    inactive_tenants = serializers.IntegerField()
    total_sites = serializers.IntegerField()
    total_users = serializers.IntegerField()
    platform_uptime = serializers.CharField()
    last_updated = serializers.DateTimeField()


class UserPlatformRoleSerializer(serializers.Serializer):
    """Serializer pour les rôles de plateforme d'un utilisateur."""
    
    user_id = serializers.IntegerField()
    username = serializers.CharField()
    email = serializers.EmailField()
    platform_roles = PlatformRoleSerializer(many=True)
    tenant_assignments = serializers.SerializerMethodField()
    
    def get_tenant_assignments(self, obj) -> list[dict]:
        """Récupérer les assignations de tenant de l'utilisateur."""
        from sitesmgmt.models import UserSiteAssignment
        assignments = UserSiteAssignment.objects.filter(
            user_id=obj['user_id'],
            is_active=True
        ).select_related('site', 'role')
        
        return [
            {
                'site_id': assignment.site.id,
                'site_name': assignment.site.name,
                'site_code': assignment.site.code,
                'tenant_name': assignment.site.tenant.name,
                'tenant_code': assignment.site.tenant.code,
                'role_name': assignment.role.name,
                'role_display_name': assignment.role.name.replace('_', ' ').title(),
                'is_default': assignment.is_default,
                'assigned_at': assignment.created_at
            }
            for assignment in assignments
        ]


class CreateTenantResponseSerializer(serializers.Serializer):
    """Serializer pour la réponse de création de tenant."""
    
    tenant = TenantSerializer()
    admin = serializers.DictField()
    default_site = serializers.DictField()
    email_sent = serializers.BooleanField()


class AcceptInvitationResponseSerializer(serializers.Serializer):
    """Serializer pour la réponse d'acceptation d'invitation."""
    
    tenant = serializers.DictField()
    role = serializers.DictField()
    site = serializers.DictField(allow_null=True)


class TenantUserSerializer(serializers.ModelSerializer):
    """Serializer pour les utilisateurs de tenant."""
    
    user_username = serializers.CharField(source='user.username', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    user_first_name = serializers.CharField(source='user.first_name', read_only=True)
    user_last_name = serializers.CharField(source='user.last_name', read_only=True)
    user_is_active = serializers.BooleanField(source='user.is_active', read_only=True)
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    tenant_code = serializers.CharField(source='tenant.code', read_only=True)
    assigned_by_username = serializers.CharField(source='assigned_by.username', read_only=True)
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    
    class Meta:
        model = TenantUser
        fields = [
            'id', 'user', 'tenant', 'role', 'is_active', 'assigned_by',
            'assigned_at', 'expires_at', 'notes',
            'user_username', 'user_email', 'user_first_name', 'user_last_name', 'user_is_active',
            'tenant_name', 'tenant_code', 'assigned_by_username', 'role_display'
        ]
        read_only_fields = ['id', 'assigned_at']
    
    def validate(self, data):
        """Validation personnalisée."""
        # Vérifier qu'il n'y a qu'un seul TENANT_OWNER par tenant
        if data.get('role') == 'TENANT_OWNER' and data.get('is_active', True):
            tenant = data.get('tenant')
            if tenant:
                existing_owner = TenantUser.objects.filter(
                    tenant=tenant,
                    role='TENANT_OWNER',
                    is_active=True
                ).exclude(pk=self.instance.pk if self.instance else None)
                
                if existing_owner.exists():
                    raise serializers.ValidationError(
                        f'Il ne peut y avoir qu\'un seul TENANT_OWNER actif par tenant. '
                        f'Un TENANT_OWNER existe déjà pour le tenant {tenant.name}.'
                    )
        
        return data


class CreateTenantUserSerializer(serializers.Serializer):
    """Serializer pour créer un utilisateur de tenant."""
    
    user_id = serializers.IntegerField()
    tenant_id = serializers.IntegerField()
    role = serializers.ChoiceField(choices=TenantUser.ROLE_CHOICES)
    expires_at = serializers.DateTimeField(required=False, allow_null=True)
    notes = serializers.CharField(required=False, allow_blank=True)
    
    def validate_user_id(self, value):
        """Vérifier que l'utilisateur existe."""
        try:
            User.objects.get(id=value)
        except User.DoesNotExist:
            raise serializers.ValidationError("L'utilisateur spécifié n'existe pas.")
        return value
    
    def validate_tenant_id(self, value):
        """Vérifier que le tenant existe."""
        try:
            Tenant.objects.get(id=value)
        except Tenant.DoesNotExist:
            raise serializers.ValidationError("Le tenant spécifié n'existe pas.")
        return value
    
    def validate(self, data):
        """Validation globale."""
        user_id = data.get('user_id')
        tenant_id = data.get('tenant_id')
        role = data.get('role')
        
        # Vérifier qu'il n'y a qu'un seul TENANT_OWNER par tenant
        if role == 'TENANT_OWNER':
            existing_owner = TenantUser.objects.filter(
                tenant_id=tenant_id,
                role='TENANT_OWNER',
                is_active=True
            )
            
            if existing_owner.exists():
                tenant = Tenant.objects.get(id=tenant_id)
                raise serializers.ValidationError(
                    f'Il ne peut y avoir qu\'un seul TENANT_OWNER actif par tenant. '
                    f'Un TENANT_OWNER existe déjà pour le tenant {tenant.name}.'
                )
        
        # Vérifier que l'utilisateur n'est pas déjà assigné à ce tenant
        existing_assignment = TenantUser.objects.filter(
            user_id=user_id,
            tenant_id=tenant_id
        )
        
        if existing_assignment.exists():
            tenant = Tenant.objects.get(id=tenant_id)
            user = User.objects.get(id=user_id)
            raise serializers.ValidationError(
                f'L\'utilisateur {user.username} est déjà assigné au tenant {tenant.name}.'
            )
        
        return data
