"""
Sérialiseurs pour la gestion des permissions et rôles dans accounts.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Permission, RolePermission, Role, UserRole
from weighing.models import PermissionLog

User = get_user_model()


class PermissionSerializer(serializers.ModelSerializer):
    """Sérialiseur pour le modèle Permission."""
    code = serializers.CharField(source='name')
    access_level = serializers.CharField(source='default_access_level', required=False)
    
    class Meta:
        model = Permission
        fields = [
            'id', 'name', 'code', 'display_name', 'description', 
            'category', 'default_access_level', 'access_level', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        name = validated_data.get('name')
        if not validated_data.get('display_name') and name:
            validated_data['display_name'] = name.replace('.', ' ').replace('_', ' ').title()
        if not validated_data.get('default_access_level'):
            validated_data['default_access_level'] = 'read'
        return super().create(validated_data)


class RoleSerializer(serializers.ModelSerializer):
    """Sérialiseur pour le modèle Role."""
    display_name = serializers.SerializerMethodField()
    is_system_role = serializers.SerializerMethodField()
    permissions_count = serializers.SerializerMethodField()
    users_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Role
        fields = [
            'id', 'name', 'display_name', 'description', 'is_active', 'is_system_role',
            'created_at', 'updated_at', 'permissions_count', 'users_count'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_display_name(self, obj):
        return obj.name.replace('_', ' ').title()
    
    def get_is_system_role(self, obj):
        system_roles = {
            'PLATFORM_SUPER_ADMIN', 'PLATFORM_ADMIN', 'PLATFORM_SUPPORT',
            'SITE_ADMIN', 'SITE_MANAGER', 'SITE_SUPERVISOR', 'OPERATOR',
            'TENANT_ADMIN', 'TENANT_OWNER', 'ADMINISTRATEUR', 'SUPERVISEUR',
        }
        return obj.name in system_roles
    
    def get_permissions_count(self, obj):
        """Compter le nombre de permissions associées au rôle."""
        return obj.permissions.count()
    
    def get_users_count(self, obj):
        """Compter le nombre d'utilisateurs ayant ce rôle."""
        return UserRole.objects.filter(role=obj, is_active=True).count()


class RolePermissionSerializer(serializers.ModelSerializer):
    """Sérialiseur pour le modèle RolePermission."""
    role_name = serializers.CharField(source='role.name', read_only=True)
    permission_name = serializers.CharField(source='permission.display_name', read_only=True)
    permission_code = serializers.CharField(source='permission.name', read_only=True)
    granted_by_username = serializers.CharField(source='granted_by.username', read_only=True)
    
    # Champs principaux pour accepter les IDs depuis le frontend
    role_id = serializers.IntegerField(write_only=True)
    permission_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = RolePermission
        fields = [
            'id', 'role', 'role_id', 'permission', 'permission_id',
            'role_name', 'permission_name', 'permission_code', 
            'access_level', 'granted_at', 'granted_by', 'granted_by_username'
        ]
        read_only_fields = ['id', 'granted_at', 'role', 'permission']
    
    def create(self, validated_data):
        """Créer une nouvelle association rôle-permission."""
        # Convertir les IDs en objets
        role_id = validated_data.pop('role_id')
        permission_id = validated_data.pop('permission_id')
        
        try:
            role = Role.objects.get(id=role_id)
            permission = Permission.objects.get(id=permission_id)
        except (Role.DoesNotExist, Permission.DoesNotExist) as e:
            raise serializers.ValidationError(f'Objet introuvable: {str(e)}')
        
        # Créer l'association
        validated_data['role'] = role
        validated_data['permission'] = permission
        
        return super().create(validated_data)


class UserRoleSerializer(serializers.ModelSerializer):
    """Sérialiseur pour le modèle UserRole."""
    role_name = serializers.CharField(source='role.name', read_only=True)
    role_description = serializers.CharField(source='role.description', read_only=True)
    user_username = serializers.CharField(source='user.username', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    user_full_name = serializers.SerializerMethodField()
    assigned_by_username = serializers.CharField(source='assigned_by.username', read_only=True)
    
    class Meta:
        model = UserRole
        fields = [
            'id', 'user', 'user_username', 'user_email', 'user_full_name',
            'role', 'role_name', 'role_description',
            'is_active', 'assigned_at', 'expires_at', 
            'assigned_by', 'assigned_by_username'
        ]
        read_only_fields = ['id', 'assigned_at']
    
    def get_user_full_name(self, obj):
        """Construire le nom complet de l'utilisateur."""
        user = obj.user
        if user.first_name and user.last_name:
            return f"{user.first_name} {user.last_name}"
        elif user.first_name:
            return user.first_name
        elif user.last_name:
            return user.last_name
        else:
            return user.username


class PermissionLogSerializer(serializers.ModelSerializer):
    """Sérialiseur pour le modèle PermissionLog."""
    user_username = serializers.CharField(source='user.username', read_only=True)
    target_user_username = serializers.CharField(source='target_user.username', read_only=True)
    permission_name = serializers.CharField(source='permission.display_name', read_only=True)
    role_name = serializers.CharField(source='role.name', read_only=True)
    
    class Meta:
        model = PermissionLog
        fields = [
            'id', 'user', 'user_username', 'action', 'target_user', 
            'target_user_username', 'permission', 'permission_name',
            'role', 'role_name', 'ip_address', 'user_agent', 
            'details', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class UserPermissionSerializer(serializers.Serializer):
    """Sérialiseur pour les permissions d'un utilisateur."""
    user = serializers.DictField()
    permissions = serializers.ListField()
    roles = serializers.ListField()


class BulkRolePermissionSerializer(serializers.Serializer):
    """Sérialiseur pour les opérations en lot sur les permissions de rôles."""
    role_id = serializers.IntegerField()
    permission_ids = serializers.ListField(
        child=serializers.IntegerField()
    )
    access_level = serializers.ChoiceField(
        choices=['read', 'write', 'admin'],
        default='read'
    )
    action = serializers.ChoiceField(
        choices=['assign', 'remove'],
        default='assign'
    )


class PermissionCategorySerializer(serializers.Serializer):
    """Sérialiseur pour les catégories de permissions."""
    category = serializers.CharField()
    permissions = PermissionSerializer(many=True)
    count = serializers.IntegerField()


class RolePermissionSummarySerializer(serializers.Serializer):
    """Sérialiseur pour un résumé des permissions de rôle."""
    role = RoleSerializer()
    permissions = PermissionSerializer(many=True)
    total_permissions = serializers.IntegerField()
    permissions_by_category = serializers.DictField()
