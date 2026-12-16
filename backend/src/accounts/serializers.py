from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from .models import UserSession
from .session_utils import get_client_session_key, get_client_ip

User = get_user_model()


class UserSessionSerializer(serializers.ModelSerializer):
    """Serialiseur pour les sessions utilisateur"""
    device_display_name = serializers.SerializerMethodField()
    time_since_activity = serializers.SerializerMethodField()
    is_current_session = serializers.SerializerMethodField()
    is_expired = serializers.SerializerMethodField()

    class Meta:
        model = UserSession
        fields = [
            'id', 'session_key', 'device_name', 'device_type', 'browser', 'os',
            'ip_address', 'location', 'is_active', 'created_at', 'last_activity',
            'expires_at', 'device_display_name', 'time_since_activity',
            'is_current_session', 'is_expired'
        ]
        read_only_fields = ['id', 'created_at', 'last_activity']
        ref_name = 'AccountsUserSession'

    def get_device_display_name(self, obj) -> str:
        """Genere un nom d'affichage pour l'appareil"""
        if obj.device_name:
            return obj.device_name
        
        device_type_names = {
            'desktop': 'Ordinateur de bureau',
            'mobile': 'Appareil mobile',
            'tablet': 'Tablette',
            'unknown': 'Appareil inconnu'
        }
        
        base_name = device_type_names.get(obj.device_type, 'Appareil')
        if obj.browser:
            return f"{base_name} ({obj.browser})"
        return base_name

    def get_time_since_activity(self, obj) -> str:
        """Calcule le temps ecoule depuis la derniere activite"""
        now = timezone.now()
        diff = now - obj.last_activity
        
        if diff.days > 0:
            return f"Il y a {diff.days} jour{'s' if diff.days > 1 else ''}"
        elif diff.seconds > 3600:  # Plus d'une heure
            hours = diff.seconds // 3600
            return f"Il y a {hours} heure{'s' if hours > 1 else ''}"
        elif diff.seconds > 60:  # Plus d'une minute
            minutes = diff.seconds // 60
            return f"Il y a {minutes} minute{'s' if minutes > 1 else ''}"
        else:
            return "A l'instant"

    def get_is_current_session(self, obj) -> bool:
        """Determine si c'est la session actuelle"""
        request = self.context.get('request')
        if not request:
            return False
        current_key = get_client_session_key(request)
        return bool(current_key and obj.session_key == current_key)

    def get_is_expired(self, obj) -> bool:
        """Verifie si la session est expiree"""
        return obj.is_expired()


class UserSessionCreateSerializer(serializers.ModelSerializer):
    """Serialiseur pour creer une nouvelle session"""
    session_key = serializers.CharField(max_length=40, required=False, write_only=True)

    class Meta:
        model = UserSession
        fields = [
            'session_key', 'device_name', 'device_type', 'browser', 'os', 'ip_address',
            'location', 'user_agent'
        ]

    def create(self, validated_data):
        """Cree une nouvelle session avec expiration automatique"""
        request = self.context.get('request')
        user = request.user

        session_key = validated_data.pop('session_key', None) or get_client_session_key(request)
        if not session_key:
            raise serializers.ValidationError({'session_key': 'Identifiant de session requis'})

        expires_at = timezone.now() + timedelta(days=30)

        ip_address = validated_data.get('ip_address')
        if not ip_address or ip_address in ('127.0.0.1', '0.0.0.0'):
            validated_data['ip_address'] = get_client_ip(request)

        if not validated_data.get('location'):
            validated_data['location'] = ''

        existing_session = UserSession.objects.filter(session_key=session_key, user=user).first()
        if existing_session:
            existing_session.is_active = True
            existing_session.expires_at = expires_at
            for key, value in validated_data.items():
                if value:
                    setattr(existing_session, key, value)
            existing_session.update_activity()
            existing_session.save()
            return existing_session

        return UserSession.objects.create(
            user=user,
            session_key=session_key,
            expires_at=expires_at,
            **validated_data,
        )


class UserSessionUpdateSerializer(serializers.ModelSerializer):
    """Serialiseur pour mettre a jour une session"""
    
    class Meta:
        model = UserSession
        fields = ['device_name', 'location']
        ref_name = 'AccountsUserSessionUpdate'