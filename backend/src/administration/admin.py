from django.contrib import admin
from django.contrib.auth import get_user_model
from .models import AuditLog

User = get_user_model()


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'action', 'target_user', 'site', 'role', 'created_at']
    list_filter = ['action', 'created_at']
    search_fields = ['user__username', 'target_user__username', 'action']
    ordering = ['-created_at']
    raw_id_fields = ['user', 'target_user', 'site', 'role']
    readonly_fields = ['created_at']
