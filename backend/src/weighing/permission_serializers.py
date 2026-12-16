"""
Serializers pour la gestion des permissions et rôles.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import PermissionLog
from accounts.models import Role, Permission, RolePermission, UserRole

User = get_user_model()


class PermissionSerializer(serializers.ModelSerializer):
    """Serializer pour les permissions."""
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    access_level_display = serializers.CharField(
        source='get_default_access_level_display', read_only=True
    )
    # Contrat API historique : Permission.name / default_access_level
    code = serializers.CharField(source='name')
    access_level = serializers.CharField(source='default_access_level', required=False)
    
    class Meta:
        model = Permission
        fields = [
            'id', 'code', 'name', 'description', 'category', 'category_display',
            'access_level', 'access_level_display', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class RoleSerializer(serializers.ModelSerializer):
    """Serializer pour les rôles."""
    display_name = serializers.SerializerMethodField()
    is_system_role = serializers.SerializerMethodField()
    permissions_count = serializers.SerializerMethodField()
    users_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Role
        fields = [
            'id', 'name', 'display_name', 'description', 'is_active',
            'is_system_role', 'permissions_count', 'users_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_display_name(self, obj) -> str:
        return obj.name.replace('_', ' ').title()

    def get_is_system_role(self, obj) -> bool:
        from core.authorization_catalog import HISTORICAL_ROLES, STANDARD_ROLES
        return obj.name in set(STANDARD_ROLES) | set(HISTORICAL_ROLES)
    
    def get_permissions_count(self, obj) -> int:
        """Retourne le nombre de permissions du rôle."""
        # Vérifier si l'objet Role a un ID (est sauvegardé en base)
        if hasattr(obj, 'id') and obj.id:
            return RolePermission.objects.filter(role=obj).count()
        else:
            # Pour les objets Role temporaires, retourner 0
            return 0
    
    def get_users_count(self, obj) -> int:
        """Retourne le nombre d'utilisateurs ayant ce rôle."""
        # Vérifier si l'objet Role a un ID (est sauvegardé en base)
        if hasattr(obj, 'id') and obj.id:
            return UserRole.objects.filter(role=obj, is_active=True).count()
        else:
            # Pour les objets Role temporaires, retourner 0
            return 0


class RolePermissionSerializer(serializers.ModelSerializer):
    """Serializer pour les permissions de rôles."""
    permission = PermissionSerializer(read_only=True)
    permission_id = serializers.IntegerField(write_only=True)
    access_level_display = serializers.CharField(source='get_access_level_display', read_only=True)
    granted_by_username = serializers.CharField(source='granted_by.username', read_only=True)
    
    class Meta:
        model = RolePermission
        fields = [
            'id', 'permission', 'permission_id', 'access_level', 'access_level_display',
            'granted_at', 'granted_by', 'granted_by_username'
        ]
        read_only_fields = ['id', 'granted_at', 'granted_by']


class UserRoleSerializer(serializers.ModelSerializer):
    """Serializer pour les rôles utilisateurs."""
    role = RoleSerializer(read_only=True)
    role_id = serializers.IntegerField(write_only=True)
    user_username = serializers.CharField(source='user.username', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    assigned_by_username = serializers.CharField(source='assigned_by.username', read_only=True)
    is_expired = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = UserRole
        fields = [
            'id', 'user', 'user_username', 'user_email', 'role', 'role_id',
            'assigned_at', 'assigned_by', 'assigned_by_username', 'is_active',
            'expires_at', 'is_expired'
        ]
        read_only_fields = ['id', 'assigned_at', 'assigned_by']


class PermissionLogSerializer(serializers.ModelSerializer):
    """Serializer pour les logs de permissions."""
    user_username = serializers.CharField(source='user.username', read_only=True)
    permission_name = serializers.CharField(source='permission.name', read_only=True)
    role_name = serializers.CharField(source='role.name', read_only=True)
    target_user_username = serializers.CharField(source='target_user.username', read_only=True)
    action_display = serializers.CharField(source='get_action_display', read_only=True)
    
    class Meta:
        model = PermissionLog
        fields = [
            'id', 'user', 'user_username', 'action', 'action_display',
            'permission', 'permission_name', 'role', 'role_name',
            'target_user', 'target_user_username', 'details', 'ip_address',
            'user_agent', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class UserPermissionSerializer(serializers.ModelSerializer):
    """Serializer pour les permissions des utilisateurs."""
    permissions = serializers.SerializerMethodField()
    roles = serializers.SerializerMethodField()
    permission_codes = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'is_active', 'is_staff', 'is_superuser', 'date_joined',
            'permissions', 'roles', 'permission_codes'
        ]
        read_only_fields = ['id', 'date_joined']
    
    def get_permissions(self, obj) -> list:
        """Retourne les permissions de l'utilisateur."""
        from core.permissions import get_user_permissions
        user_permissions = get_user_permissions(obj)
        return PermissionSerializer(user_permissions, many=True).data
    
    def get_roles(self, obj) -> list:
        """Retourne les rôles de l'utilisateur."""
        from core.permissions import get_user_roles
        user_roles = get_user_roles(obj)
        return RoleSerializer(user_roles, many=True).data
    
    def get_permission_codes(self, obj) -> list[str]:
        """Retourne les codes des permissions de l'utilisateur."""
        from core.permissions import get_user_permissions
        user_permissions = get_user_permissions(obj)
        return [p.name for p in user_permissions]


class PermissionCheckSerializer(serializers.Serializer):
    """Serializer pour vérifier les permissions."""
    permission_code = serializers.CharField(max_length=100)
    has_permission = serializers.BooleanField(read_only=True)


class RoleAssignmentSerializer(serializers.Serializer):
    """Serializer pour l'assignation de rôles."""
    user_id = serializers.IntegerField()
    role_id = serializers.IntegerField()
    expires_at = serializers.DateTimeField(required=False, allow_null=True)


class PermissionAssignmentSerializer(serializers.Serializer):
    """Serializer pour l'assignation de permissions."""
    role_id = serializers.IntegerField()
    permission_id = serializers.IntegerField()
    access_level = serializers.ChoiceField(
        choices=Permission.ACCESS_LEVEL_CHOICES,
        default='READ'
    )
