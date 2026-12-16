from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import AuditLog, UserSession, WelcomeEmail
from sitesmgmt.models import UserSiteAssignment, UserSiteSession
from django.utils.translation import gettext_lazy as _

User = get_user_model()

class UserSiteAssignmentSerializer(serializers.ModelSerializer):
    """Serialiseur unifie pour les assignations utilisateur-site"""
    site_name = serializers.CharField(source='site.name', read_only=True)
    site_code = serializers.CharField(source='site.code', read_only=True)
    role_label = serializers.CharField(source='role.name', read_only=True)
    role_key = serializers.CharField(source='role.name', read_only=True)
    user_username = serializers.CharField(source='user.username', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = UserSiteAssignment
        fields = [
            'id', 'user', 'site', 'role', 'session_type', 'starts_at', 'ends_at',
            'is_active', 'is_default', 'created_at', 'updated_at', 'created_by',
            'site_name', 'site_code', 'role_label', 'role_key',
            'user_username', 'user_email'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by']
    
    def validate(self, data):
        """Validation unifiee"""
        # Verifier que l'utilisateur n'a pas deja acces a ce site
        if self.instance is None:  # Nouvelle assignation
            existing_assignment = UserSiteAssignment.objects.filter(
                user=data['user'],
                site=data['site'],
                role=data['role'],
                is_active=True
            ).exists()
            
            if existing_assignment:
                raise serializers.ValidationError("L'utilisateur a deja acces a ce site avec ce role")
        
        # Validation des sessions temporaires
        if data.get('session_type') == 'TEMPORAIRE':
            if not data.get('starts_at') or not data.get('ends_at'):
                raise serializers.ValidationError(
                    'Les dates de debut et de fin sont requises pour une session temporaire'
                )
            
            if data['starts_at'] >= data['ends_at']:
                raise serializers.ValidationError(
                    'La date de fin doit etre posterieure a la date de debut'
                )
        
        # Gerer le site par defaut
        if data.get('is_default', False):
            # Desactiver les autres sites par defaut pour cet utilisateur
            UserSiteAssignment.objects.filter(
                user=data['user'],
                is_default=True,
                is_active=True
            ).exclude(id=getattr(self.instance, 'id', None)).update(is_default=False)
        
        return data
    
    def create(self, validated_data):
        """Creer l'assignation avec l'utilisateur qui l'a creee"""
        request = self.context.get('request')
        if request and hasattr(request, 'user'):
            validated_data['created_by'] = request.user
        
        return super().create(validated_data)

class UserSiteSessionSerializer(serializers.ModelSerializer):
    """Serialiseur pour les sessions utilisateur-site"""
    site_name = serializers.CharField(source='site.name', read_only=True)
    role_label = serializers.CharField(source='role.name', read_only=True)
    
    class Meta:
        model = UserSiteSession
        fields = [
            'id', 'user', 'site', 'assignment', 'session_type', 'starts_at', 'ends_at',
            'is_active', 'ip_address', 'user_agent', 'created_at', 'updated_at',
            'site_name', 'role_label'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

class AuditLogSerializer(serializers.ModelSerializer):
    """Serialiseur pour les logs d'audit"""
    user_username = serializers.CharField(source='user.username', read_only=True)
    target_user_username = serializers.CharField(source='target_user.username', read_only=True)
    site_name = serializers.CharField(source='site.name', read_only=True)
    role_label = serializers.CharField(source='role.name', read_only=True)
    
    class Meta:
        model = AuditLog
        fields = [
            'id', 'user', 'action', 'target_user', 'site', 'role', 'details',
            'ip_address', 'user_agent', 'created_at',
            'user_username', 'target_user_username', 'site_name', 'role_label'
        ]
        read_only_fields = ['id', 'created_at']

class AssignSiteRequestSerializer(serializers.Serializer):
    """Serialiseur pour les requetes d'assignation de site"""
    site_id = serializers.IntegerField()
    role_id = serializers.CharField()
    session_type = serializers.ChoiceField(
        choices=[('PERMANENTE', 'Session permanente'), ('TEMPORAIRE', 'Session temporaire')],
        default='PERMANENTE'
    )
    starts_at = serializers.DateTimeField(required=False, allow_null=True)
    ends_at = serializers.DateTimeField(required=False, allow_null=True)
    
    def validate(self, data):
        """Validation des donnees d'assignation"""
        if data.get('session_type') == 'TEMPORAIRE':
            if not data.get('starts_at') or not data.get('ends_at'):
                raise serializers.ValidationError(
                    'Les dates de debut et de fin sont requises pour une session temporaire'
                )
            
            if data['starts_at'] >= data['ends_at']:
                raise serializers.ValidationError(
                    'La date de fin doit etre posterieure a la date de debut'
                )
        
        return data

class AssignSiteResponseSerializer(serializers.Serializer):
    """Serialiseur pour les reponses d'assignation de site"""
    success = serializers.BooleanField()
    message = serializers.CharField()
    assignment_id = serializers.CharField()
    session_id = serializers.CharField(required=False, allow_null=True)
    assignment = UserSiteAssignmentSerializer(required=False)

class UserSessionSerializer(serializers.ModelSerializer):
    """
    Serializer pour la gestion des sessions utilisateur.
    """
    user_username = serializers.CharField(source='user.username', read_only=True)
    user_full_name = serializers.CharField(source='user.get_full_name', read_only=True)
    site_name = serializers.CharField(source='site.name', read_only=True)
    site_code = serializers.CharField(source='site.code', read_only=True)
    role_name = serializers.SerializerMethodField()
    
    class Meta:
        model = UserSession
        fields = [
            'id', 'user', 'site', 'session_type', 'max_sessions', 'session_timeout',
            'allowed_hours_start', 'allowed_hours_end', 'can_read', 'can_write',
            'can_delete', 'can_admin', 'device_limit', 'concurrent_sessions',
            'ip_whitelist', 'is_active', 'created_by', 'created_at', 'updated_at',
            'user_username', 'user_full_name', 'site_name', 'site_code', 'role_name'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']
        ref_name = 'AdministrationUserSession'
    
    def get_role_name(self, obj) -> str | None:
        """Obtient le nom du role de l'utilisateur sur ce site."""
        try:
            assignment = obj.user.usersiteassignment_set.filter(site=obj.site).first()
            if assignment and assignment.role:
                return assignment.role.name
        except:
            pass
        return None
    
    def validate_session_timeout(self, value):
        """Valide le timeout de session selon le type."""
        session_type = self.initial_data.get('session_type', 'temporaire')
        if session_type == 'permanent' and value != 0:
            raise serializers.ValidationError(
                "Le timeout doit etre 0 pour une session permanente."
            )
        elif session_type == 'temporaire' and value == 0:
            raise serializers.ValidationError(
                "Le timeout ne peut pas etre 0 pour une session temporaire."
            )
        return value
    
    def validate_allowed_hours(self, data):
        """Valide les heures d'acces."""
        start = data.get('allowed_hours_start')
        end = data.get('allowed_hours_end')
        
        if start and end and start >= end:
            raise serializers.ValidationError(
                "L'heure de debut doit etre anterieure a l'heure de fin."
            )
        
        return data
    
    def create(self, validated_data):
        """Cree une nouvelle session avec l'utilisateur actuel comme createur."""
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class UserSessionUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer pour la mise a jour des sessions utilisateur.
    """
    class Meta:
        model = UserSession
        fields = [
            'session_type', 'max_sessions', 'session_timeout',
            'allowed_hours_start', 'allowed_hours_end', 'can_read', 'can_write',
            'can_delete', 'can_admin', 'device_limit', 'concurrent_sessions',
            'ip_whitelist', 'is_active'
        ]
        ref_name = 'AdministrationUserSessionUpdate'
    
    def validate_session_timeout(self, value):
        """Valide le timeout de session selon le type."""
        instance = self.instance
        if instance and instance.session_type == 'permanent' and value != 0:
            raise serializers.ValidationError(
                "Le timeout doit etre 0 pour une session permanente."
            )
        elif instance and instance.session_type == 'temporaire' and value == 0:
            raise serializers.ValidationError(
                "Le timeout ne peut pas etre 0 pour une session temporaire."
            )
        return value


class WelcomeEmailSerializer(serializers.ModelSerializer):
    """
    Serializer pour la gestion des emails de bienvenue.
    """
    user_username = serializers.CharField(source='user.username', read_only=True)
    user_full_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = WelcomeEmail
        fields = [
            'id', 'user', 'subject', 'template_name', 'context_data', 'status',
            'sent_at', 'error_message', 'retry_count', 'created_by', 'created_at',
            'updated_at', 'user_username', 'user_full_name', 'user_email',
            'created_by_username'
        ]
        read_only_fields = [
            'id', 'status', 'sent_at', 'error_message', 'retry_count',
            'created_at', 'updated_at'
        ]
    
    def validate_template_name(self, value):
        """Valide le nom du template."""
        valid_templates = ['welcome_user', 'welcome_admin', 'welcome_supervisor']
        if value not in valid_templates:
            raise serializers.ValidationError(
                f"Template invalide. Valeurs autorisees : {', '.join(valid_templates)}"
            )
        return value
    
    def create(self, validated_data):
        """Cree un nouvel email de bienvenue avec l'utilisateur actuel comme createur."""
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class WelcomeEmailSendSerializer(serializers.Serializer):
    """
    Serializer pour l'envoi d'emails de bienvenue.
    """
    user_id = serializers.IntegerField(
        help_text="ID de l'utilisateur destinataire"
    )
    
    template_name = serializers.ChoiceField(
        choices=[
            ('welcome_user', 'Utilisateur standard'),
            ('welcome_admin', 'Administrateur'),
            ('welcome_supervisor', 'Superviseur')
        ],
        default='welcome_user',
        help_text="Template d'email a utiliser"
    )
    
    custom_subject = serializers.CharField(
        max_length=200,
        required=False,
        help_text="Sujet personnalise (optionnel)"
    )
    
    include_site_info = serializers.BooleanField(
        default=True,
        help_text="Inclure les informations des sites assignes"
    )
    
    include_credentials = serializers.BooleanField(
        default=True,
        help_text="Inclure les informations de connexion"
    )
    
    additional_message = serializers.CharField(
        max_length=1000,
        required=False,
        help_text="Message additionnel personnalise"
    )


class SessionPermissionSerializer(serializers.Serializer):
    """
    Serializer pour la gestion des permissions de session.
    """
    permission_name = serializers.ChoiceField(
        choices=['read', 'write', 'delete', 'admin'],
        help_text="Nom de la permission a modifier"
    )
    
    value = serializers.BooleanField(
        help_text="Valeur de la permission (true = autoriser, false = interdire, null = utiliser le role)"
    )
    
    reason = serializers.CharField(
        max_length=500,
        required=False,
        help_text="Raison de la modification de permission"
    )
    
    expires_at = serializers.DateTimeField(
        required=False,
        help_text="Date d'expiration de la permission (optionnel)"
    )


class SessionSummarySerializer(serializers.Serializer):
    """
    Serializer pour le resume des sessions d'un utilisateur.
    """
    user_id = serializers.IntegerField()
    total_sessions = serializers.IntegerField()
    active_sessions = serializers.IntegerField()
    permanent_sessions = serializers.IntegerField()
    temporary_sessions = serializers.IntegerField()
    sites_with_admin = serializers.IntegerField()
    total_max_sessions = serializers.IntegerField()
    sessions_by_site = serializers.ListField(
        child=serializers.DictField()
    )


class ResetPasswordSerializer(serializers.Serializer):
    """Serializer pour la reinitialisation de mot de passe."""
    reason = serializers.CharField(
        max_length=200, 
        required=False, 
        default='Reinitialisation administrative',
        help_text=_('Raison de la reinitialisation')
    )
    send_email = serializers.BooleanField(
        default=True,
        help_text=_('Envoyer un email avec le nouveau mot de passe')
    )
    force_change = serializers.BooleanField(
        default=True,
        help_text=_('Forcer le changement de mot de passe a la prochaine connexion')
    )

    def validate(self, data):
        """Validation generale."""
        return data
