"""
Serializers pour le système de notifications.
"""
from rest_framework import serializers
from .models import RealTimeNotification, NotificationTemplate, NotificationPreference

class NotificationSerializer(serializers.ModelSerializer):
    """Serializer pour les notifications."""
    
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    time_ago = serializers.SerializerMethodField()
    
    class Meta:
        model = RealTimeNotification
        fields = [
            'id', 'type', 'type_display', 'title', 'message', 'data',
            'read', 'created_at', 'read_at', 'time_ago'
        ]
        read_only_fields = ['id', 'created_at', 'read_at']
    
    def get_time_ago(self, obj) -> str:
        """Retourne le temps écoulé depuis la création."""
        from django.utils import timezone
        from django.utils.timesince import timesince
        
        return timesince(obj.created_at, timezone.now())

class NotificationCreateSerializer(serializers.ModelSerializer):
    """Serializer pour la création de notifications."""
    
    class Meta:
        model = RealTimeNotification
        fields = ['type', 'title', 'message', 'data']
    
    def create(self, validated_data):
        """Crée une notification pour l'utilisateur connecté."""
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

class NotificationTemplateSerializer(serializers.ModelSerializer):
    """Serializer pour les templates de notifications."""
    
    class Meta:
        model = NotificationTemplate
        fields = [
            'id', 'type', 'title_template', 'message_template',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

class NotificationPreferenceSerializer(serializers.ModelSerializer):
    """Serializer pour les préférences de notification."""
    
    class Meta:
        model = NotificationPreference
        fields = [
            'weighing_started', 'weighing_completed', 'weighing_rejected',
            'weekly_summary', 'stock_low', 'system_alert',
            'email_notifications', 'push_notifications'
        ]
    
    def create(self, validated_data):
        """Crée les préférences pour l'utilisateur connecté."""
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)
    
    def update(self, instance, validated_data):
        """Met à jour les préférences."""
        return super().update(instance, validated_data)