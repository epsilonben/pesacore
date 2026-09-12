"""
Admin interface for notifications app.
"""
from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import RealTimeNotification, NotificationTemplate, NotificationPreference


@admin.register(RealTimeNotification)
class RealTimeNotificationAdmin(admin.ModelAdmin):
    """
    Admin interface for Notification model.
    """
    list_display = [
        'id', 'user', 'type', 'title', 'read', 'created_at'
    ]
    
    list_filter = [
        'type', 'read', 'created_at'
    ]
    
    search_fields = [
        'user__username', 'user__email', 'title', 'message'
    ]
    
    ordering = ['-created_at']
    
    readonly_fields = [
        'id', 'created_at', 'read_at'
    ]
    
    fieldsets = (
        (None, {
            'fields': ('user', 'type', 'title', 'message')
        }),
        (_('Données'), {
            'fields': ('data',),
            'classes': ('collapse',)
        }),
        (_('Statut'), {
            'fields': ('read', 'read_at')
        }),
        (_('Dates'), {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """
        Optimize queryset with select_related.
        """
        return super().get_queryset(request).select_related('user')
    
    def has_add_permission(self, request):
        """
        Allow adding notifications.
        """
        return True
    
    def has_change_permission(self, request, obj=None):
        """
        Allow changing notifications.
        """
        return True
    
    def has_delete_permission(self, request, obj=None):
        """
        Allow deleting notifications.
        """
        return True


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    """
    Admin interface for NotificationTemplate model.
    """
    list_display = [
        'type', 'title_template', 'is_active', 'created_at', 'updated_at'
    ]
    
    list_filter = [
        'type', 'is_active', 'created_at'
    ]
    
    search_fields = [
        'type', 'title_template', 'message_template'
    ]
    
    ordering = ['type']
    
    readonly_fields = [
        'created_at', 'updated_at'
    ]


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    """
    Admin interface for NotificationPreference model.
    """
    list_display = [
        'user', 'weighing_started', 'weighing_completed', 'weighing_rejected',
        'weekly_summary', 'stock_low', 'system_alert', 'push_notifications'
    ]
    
    list_filter = [
        'weighing_started', 'weighing_completed', 'weighing_rejected',
        'weekly_summary', 'stock_low', 'system_alert', 'push_notifications'
    ]
    
    search_fields = [
        'user__username', 'user__email'
    ]
    
    ordering = ['user__username']
    
    readonly_fields = [
        'created_at', 'updated_at'
    ]
