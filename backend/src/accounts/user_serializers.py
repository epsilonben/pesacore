"""
Serializers pour la gestion des utilisateurs.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Serializer pour la lecture des utilisateurs."""
    full_name = serializers.SerializerMethodField()
    is_online = serializers.SerializerMethodField()
    last_login_formatted = serializers.SerializerMethodField()
    date_joined_formatted = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 'full_name',
            'is_active', 'is_staff', 'is_superuser', 'date_joined', 'last_login',
            'is_online', 'last_login_formatted', 'date_joined_formatted'
        ]
        read_only_fields = ['id', 'date_joined', 'last_login']
    
    def get_full_name(self, obj) -> str:
        """Retourne le nom complet de l'utilisateur."""
        if obj.first_name and obj.last_name:
            return f"{obj.first_name} {obj.last_name}"
        return obj.username
    
    def get_is_online(self, obj) -> bool:
        """Vérifie si l'utilisateur est en ligne."""
        # Ici, vous pourriez implémenter une logique pour vérifier
        # si l'utilisateur est actuellement connecté
        return False
    
    def get_last_login_formatted(self, obj) -> str:
        """Retourne la dernière connexion formatée."""
        if obj.last_login:
            return obj.last_login.strftime('%d/%m/%Y %H:%M')
        return 'Jamais connecté'
    
    def get_date_joined_formatted(self, obj) -> str:
        """Retourne la date d'inscription formatée."""
        return obj.date_joined.strftime('%d/%m/%Y %H:%M')


class UserCreateSerializer(serializers.ModelSerializer):
    """Serializer pour la création d'utilisateurs."""
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'first_name', 'last_name', 'password', 'password_confirm',
            'is_active', 'is_staff'
        ]
    
    def validate(self, attrs):
        """Valide les données de création."""
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Les mots de passe ne correspondent pas.")
        return attrs
    
    def validate_email(self, value):
        """Valide l'email unique."""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Un utilisateur avec cet email existe déjà.")
        return value
    
    def validate_username(self, value):
        """Valide le nom d'utilisateur unique."""
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Un utilisateur avec ce nom d'utilisateur existe déjà.")
        return value
    
    def create(self, validated_data):
        """Crée un nouvel utilisateur."""
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer pour la mise à jour des utilisateurs."""
    password = serializers.CharField(write_only=True, required=False, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True, required=False)
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'first_name', 'last_name', 'password', 'password_confirm',
            'is_active', 'is_staff'
        ]
        ref_name = 'AccountsUserUpdate'
    
    def validate(self, attrs):
        """Valide les données de mise à jour."""
        if 'password' in attrs and 'password_confirm' in attrs:
            if attrs['password'] != attrs['password_confirm']:
                raise serializers.ValidationError("Les mots de passe ne correspondent pas.")
        return attrs
    
    def validate_email(self, value):
        """Valide l'email unique."""
        if User.objects.filter(email=value).exclude(pk=self.instance.pk).exists():
            raise serializers.ValidationError("Un utilisateur avec cet email existe déjà.")
        return value
    
    def validate_username(self, value):
        """Valide le nom d'utilisateur unique."""
        if User.objects.filter(username=value).exclude(pk=self.instance.pk).exists():
            raise serializers.ValidationError("Un utilisateur avec ce nom d'utilisateur existe déjà.")
        return value
    
    def update(self, instance, validated_data):
        """Met à jour l'utilisateur."""
        if 'password' in validated_data:
            password = validated_data.pop('password')
            validated_data.pop('password_confirm', None)
            instance.set_password(password)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        return instance


class UserPasswordResetSerializer(serializers.Serializer):
    """Serializer pour la réinitialisation de mot de passe."""
    new_password = serializers.CharField(validators=[validate_password])
    new_password_confirm = serializers.CharField()
    
    def validate(self, attrs):
        """Valide les mots de passe."""
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("Les mots de passe ne correspondent pas.")
        return attrs


class UserBulkActionSerializer(serializers.Serializer):
    """Serializer pour les actions en lot sur les utilisateurs."""
    user_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1,
        help_text="Liste des IDs des utilisateurs"
    )
    action = serializers.ChoiceField(
        choices=['activate', 'deactivate', 'delete'],
        help_text="Action à effectuer"
    )
    reason = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text="Raison de l'action"
    )
    
    def validate_user_ids(self, value):
        """Valide que les IDs d'utilisateurs existent."""
        existing_ids = User.objects.filter(id__in=value).values_list('id', flat=True)
        missing_ids = set(value) - set(existing_ids)
        
        if missing_ids:
            raise serializers.ValidationError(
                f"Utilisateurs non trouvés: {list(missing_ids)}"
            )
        
        return value
