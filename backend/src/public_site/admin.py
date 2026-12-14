from django.contrib import admin
from .models import AccessRequest


@admin.register(AccessRequest)
class AccessRequestAdmin(admin.ModelAdmin):
    list_display = (
        'reference',
        'status',
        'request_type',
        'company_name',
        'email',
        'created_at',
    )
    list_filter = ('status', 'request_type', 'created_at')
    search_fields = ('reference', 'email', 'company_name', 'first_name', 'last_name')
    readonly_fields = (
        'reference',
        'privacy_accepted',
        'privacy_accepted_at',
        'source_ip',
        'user_agent',
        'created_at',
        'updated_at',
    )
    ordering = ('-created_at',)
