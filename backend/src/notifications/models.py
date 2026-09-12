"""
Modèles pour le système de notifications en temps réel.
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
import uuid

User = get_user_model()

class RealTimeNotificationType(models.TextChoices):
    WEIGHING_STARTED = 'weighing_started', 'Pesée démarrée'
    WEIGHING_COMPLETED = 'weighing_completed', 'Pesée terminée'
    WEIGHING_REJECTED = 'weighing_rejected', 'Pesée refoulée'
    WEEKLY_SUMMARY = 'weekly_summary', 'Résumé hebdomadaire'
    STOCK_LOW = 'stock_low', 'Stock faible'
    SYSTEM_ALERT = 'system_alert', 'Alerte système'

class RealTimeNotification(models.Model):
    """Modèle pour les notifications utilisateur."""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='realtime_notifications')
    type = models.CharField(max_length=50, choices=RealTimeNotificationType.choices)
    title = models.CharField(max_length=200)
    message = models.TextField()
    data = models.JSONField(default=dict, blank=True)
    read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'read']),
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['type']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.user.username}"
    
    def mark_as_read(self):
        """Marque la notification comme lue."""
        if not self.read:
            self.read = True
            self.read_at = timezone.now()
            self.save(update_fields=['read', 'read_at'])

class NotificationTemplate(models.Model):
    """Modèle pour les templates de notifications."""
    
    type = models.CharField(max_length=50, choices=RealTimeNotificationType.choices, unique=True)
    title_template = models.CharField(max_length=200)
    message_template = models.TextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['type']
    
    def __str__(self):
        return f"Template {self.get_type_display()}"
    
    def render(self, context: dict) -> dict:
        """Rend le template avec le contexte fourni."""
        try:
            title = self.title_template.format(**context)
            message = self.message_template.format(**context)
            return {
                'title': title,
                'message': message
            }
        except KeyError as e:
            # Si une clé manque dans le contexte, utiliser le template tel quel
            return {
                'title': self.title_template,
                'message': self.message_template
            }

class NotificationPreference(models.Model):
    """Préférences de notification par utilisateur."""
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='notification_preferences')
    weighing_started = models.BooleanField(default=True)
    weighing_completed = models.BooleanField(default=True)
    weighing_rejected = models.BooleanField(default=True)
    weekly_summary = models.BooleanField(default=True)
    stock_low = models.BooleanField(default=True)
    system_alert = models.BooleanField(default=True)
    email_notifications = models.BooleanField(default=False)
    push_notifications = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Préférence de notification"
        verbose_name_plural = "Préférences de notification"
    
    def __str__(self):
        return f"Préférences de {self.user.username}"
    
    def is_enabled_for_type(self, notification_type: str) -> bool:
        """Vérifie si les notifications sont activées pour un type donné."""
        if not self.push_notifications:
            return False
        
        type_mapping = {
            RealTimeNotificationType.WEIGHING_STARTED: self.weighing_started,
            RealTimeNotificationType.WEIGHING_COMPLETED: self.weighing_completed,
            RealTimeNotificationType.WEIGHING_REJECTED: self.weighing_rejected,
            RealTimeNotificationType.WEEKLY_SUMMARY: self.weekly_summary,
            RealTimeNotificationType.STOCK_LOW: self.stock_low,
            RealTimeNotificationType.SYSTEM_ALERT: self.system_alert,
        }
        
        return type_mapping.get(notification_type, True)