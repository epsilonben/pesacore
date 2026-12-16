"""
Serializer intelligent pour la création/sélection d'utilisateurs.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.utils.crypto import get_random_string

User = get_user_model()


class SmartUserSerializer(serializers.Serializer):
    """
    Serializer intelligent qui peut soit créer un nouvel utilisateur,
    soit sélectionner un utilisateur existant.
    """
    
    # Champs pour la création d'utilisateur
    username = serializers.CharField(required=False, allow_blank=True)
    email = serializers.EmailField(required=False, allow_blank=True)
    first_name = serializers.CharField(required=False, allow_blank=True)
    last_name = serializers.CharField(required=False, allow_blank=True)
    phone = serializers.CharField(required=False, allow_blank=True)
    
    # Champ pour la sélection d'utilisateur existant
    user_id = serializers.IntegerField(required=False)
    
    # Mode d'opération
    mode = serializers.ChoiceField(choices=['create', 'select'], default='create')
    
    def validate(self, attrs):
        """Validation globale selon le mode."""
        mode = attrs.get('mode', 'create')
        
        if mode == 'create':
            # Validation pour la création
            required_fields = ['username', 'email', 'first_name', 'last_name']
            for field in required_fields:
                if not attrs.get(field):
                    raise serializers.ValidationError(f"Le champ '{field}' est requis pour la création d'utilisateur.")
            
            # Vérifier l'unicité
            if User.objects.filter(username=attrs['username']).exists():
                raise serializers.ValidationError("Un utilisateur avec ce nom d'utilisateur existe déjà.")
            
            if User.objects.filter(email=attrs['email']).exists():
                raise serializers.ValidationError("Un utilisateur avec cet email existe déjà.")
                
        elif mode == 'select':
            # Validation pour la sélection
            user_id = attrs.get('user_id')
            if not user_id:
                raise serializers.ValidationError("L'ID utilisateur est requis pour la sélection.")
            
            try:
                User.objects.get(id=user_id)
            except User.DoesNotExist:
                raise serializers.ValidationError("L'utilisateur spécifié n'existe pas.")
        
        return attrs
    
    def create(self, validated_data):
        """Crée un nouvel utilisateur ou retourne un utilisateur existant."""
        mode = validated_data.get('mode', 'create')
        
        if mode == 'create':
            # Créer un nouvel utilisateur
            user_data = {
                'username': validated_data['username'],
                'email': validated_data['email'],
                'first_name': validated_data['first_name'],
                'last_name': validated_data['last_name'],
                'is_active': True
            }
            
            # Générer un mot de passe temporaire
            temp_password = get_random_string(12)
            
            # Créer l'utilisateur
            user = User.objects.create_user(**user_data)
            user.set_password(temp_password)
            user.save()
            
            # Ajouter le mot de passe temporaire aux données retournées
            user.temp_password = temp_password
            user.created_new = True
            
            return user
            
        else:
            # Retourner l'utilisateur existant
            user = User.objects.get(id=validated_data['user_id'])
            user.created_new = False
            return user


class SimpleUserCreateSerializer(serializers.ModelSerializer):
    """Serializer simple pour la création d'utilisateurs (rétrocompatibilité)."""
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'first_name', 'last_name', 'is_active'
        ]
    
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
        """Crée un nouvel utilisateur avec un mot de passe temporaire."""
        # Générer un mot de passe temporaire
        temp_password = get_random_string(12)
        
        # Créer l'utilisateur
        user = User.objects.create_user(**validated_data)
        user.set_password(temp_password)
        user.save()
        
        # Ajouter le mot de passe temporaire aux données retournées pour le frontend
        user.temp_password = temp_password
        
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer pour la modification d'un utilisateur existant.
    """
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'first_name', 'last_name', 'is_active'
        ]
        ref_name = 'PlatformUserUpdate'
    
    def validate_email(self, value):
        """Valide l'email unique (sauf pour l'utilisateur actuel)."""
        if self.instance and User.objects.filter(email=value).exclude(id=self.instance.id).exists():
            raise serializers.ValidationError("Un utilisateur avec cet email existe déjà.")
        return value
    
    def validate_username(self, value):
        """Valide le nom d'utilisateur unique (sauf pour l'utilisateur actuel)."""
        if self.instance and User.objects.filter(username=value).exclude(id=self.instance.id).exists():
            raise serializers.ValidationError("Un utilisateur avec ce nom d'utilisateur existe déjà.")
        return value
    
    def update(self, instance, validated_data):
        """Met à jour l'utilisateur."""
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class ChangePasswordSerializer(serializers.Serializer):
    """
    Serializer pour le changement de mot de passe d'un utilisateur.
    """
    
    new_password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True)
    
    def validate(self, attrs):
        """Validation globale du changement de mot de passe."""
        new_password = attrs.get('new_password')
        confirm_password = attrs.get('confirm_password')
        
        # Vérifier que les mots de passe correspondent
        if new_password != confirm_password:
            raise serializers.ValidationError("Les mots de passe ne correspondent pas.")
        
        # Valider la force du mot de passe
        validate_password(new_password)
        
        return attrs
    
    def save(self, user):
        """Change le mot de passe de l'utilisateur."""
        new_password = self.validated_data['new_password']
        user.set_password(new_password)
        user.save()
        return user


class UserListSerializer(serializers.ModelSerializer):
    """
    Serializer pour la liste des utilisateurs avec informations de base.
    """
    
    # Champs calculés
    full_name = serializers.SerializerMethodField()
    role_name = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    # S'assurer que last_login est toujours retourné, même s'il est null
    last_login = serializers.DateTimeField(read_only=True, allow_null=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 'full_name',
            'is_active', 'is_staff', 'is_superuser', 'status',
            'date_joined', 'last_login', 'role_name'
        ]
    
    def to_representation(self, instance):
        """Personnaliser la représentation pour s'assurer que last_login est bien retourné"""
        representation = super().to_representation(instance)
        
        # S'assurer que last_login est bien retourné (DRF le formate automatiquement en ISO)
        if instance.last_login is None:
            representation['last_login'] = None
        
        return representation
    
    def get_full_name(self, obj) -> str:
        """Retourne le nom complet de l'utilisateur."""
        if obj.first_name and obj.last_name:
            return f"{obj.first_name} {obj.last_name}"
        elif obj.first_name:
            return obj.first_name
        elif obj.last_name:
            return obj.last_name
        else:
            return obj.username.title()
    
    def get_role_name(self, obj) -> str | None:
        """Retourne le nom du rôle de l'utilisateur."""
        # Pour l'instant, retourner None car il n'y a pas de relation directe
        # TODO: Implémenter la logique de récupération du rôle
        return None
    
    def get_status(self, obj) -> str:
        """Retourne le statut de l'utilisateur."""
        if obj.is_active:
            return 'ACTIVE'
        else:
            return 'BLOCKED'
