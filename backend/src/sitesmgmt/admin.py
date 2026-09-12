"""
Admin interface for sitesmgmt app.
"""
from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.contrib import messages
from .models import Site, Tenant, UserSiteAssignment, UserSiteSession


@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    """
    Admin interface for Tenant model.
    """
    list_display = [
        'name', 'code', 'is_active', 'is_blocked', 'sites_count', 'created_at'
    ]
    
    list_filter = ['is_active', 'is_blocked', 'created_at']
    
    search_fields = ['name', 'code']
    
    ordering = ['name']
    
    readonly_fields = ['created_at', 'updated_at', 'sites_count']
    
    fieldsets = (
        (None, {
            'fields': ('name', 'code', 'is_active')
        }),
        (_('Statut de blocage'), {
            'fields': ('is_blocked', 'blocked_at', 'blocked_by', 'block_reason'),
            'classes': ('collapse',)
        }),
        (_('Dates'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activate_tenants', 'deactivate_tenants', 'block_tenants', 'unblock_tenants']
    
    def sites_count(self, obj):
        """Compte le nombre de sites du tenant"""
        return obj.sites.count()
    sites_count.short_description = _('Nombre de sites')
    
    def activate_tenants(self, request, queryset):
        """Activer les tenants selectionnes"""
        updated = queryset.update(is_active=True, is_blocked=False)
        self.message_user(
            request,
            f'{updated} tenant(s) ont ete active(s) avec succes.',
            messages.SUCCESS
        )
    activate_tenants.short_description = "Activer les tenants selectionnes"
    
    def deactivate_tenants(self, request, queryset):
        """Desactiver les tenants selectionnes"""
        updated = queryset.update(is_active=False)
        self.message_user(
            request,
            f'{updated} tenant(s) ont ete desactive(s) avec succes.',
            messages.SUCCESS
        )
    deactivate_tenants.short_description = "Desactiver les tenants selectionnes"
    
    def block_tenants(self, request, queryset):
        """Bloquer les tenants selectionnes"""
        for tenant in queryset:
            tenant.is_blocked = True
            tenant.blocked_by = request.user
            tenant.save()
        
        self.message_user(
            request,
            f'{queryset.count()} tenant(s) ont ete bloque(s) avec succes.',
            messages.SUCCESS
        )
    block_tenants.short_description = "Bloquer les tenants selectionnes"
    
    def unblock_tenants(self, request, queryset):
        """Debloquer les tenants selectionnes"""
        updated = queryset.update(is_blocked=False, blocked_by=None, block_reason='')
        self.message_user(
            request,
            f'{updated} tenant(s) ont ete debloque(s) avec succes.',
            messages.SUCCESS
        )
    unblock_tenants.short_description = "Debloquer les tenants selectionnes"
    
    def get_queryset(self, request):
        """Optimise les requetes avec select_related et annotate"""
        return super().get_queryset(request).prefetch_related('sites')


@admin.register(Site)
class SiteAdmin(admin.ModelAdmin):
    """
    Admin interface for Site model.
    """
    list_display = [
        'name', 'code', 'tenant', 'site_type', 'timezone', 'is_active', 'is_blocked', 'created_at'
    ]
    
    list_filter = ['is_active', 'is_blocked', 'site_type', 'timezone', 'tenant', 'created_at']
    
    search_fields = ['name', 'code', 'address', 'contact_phone', 'contact_email', 'tenant__name']
    
    ordering = ['tenant__name', 'name']
    
    readonly_fields = ['created_at', 'updated_at', 'sites_count']
    
    fieldsets = (
        (None, {
            'fields': ('name', 'code', 'tenant', 'site_type', 'is_active')
        }),
        (_('Configuration'), {
            'fields': ('timezone',)
        }),
        (_('Contact'), {
            'fields': ('address', 'contact_phone', 'contact_email')
        }),
        (_('Parametres specifiques'), {
            'fields': ('params_pont', 'params_reseau'),
            'classes': ('collapse',)
        }),
        (_('Statut de blocage'), {
            'fields': ('is_blocked', 'blocked_at', 'blocked_by', 'block_reason'),
            'classes': ('collapse',)
        }),
        (_('Dates'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activate_sites', 'deactivate_sites', 'block_sites', 'unblock_sites']
    
    def sites_count(self, obj):
        """Compte le nombre de sites du tenant"""
        return obj.tenant.sites.count()
    sites_count.short_description = _('Sites du tenant')
    
    def activate_sites(self, request, queryset):
        """Activer les sites selectionnes"""
        updated = queryset.update(is_active=True, is_blocked=False)
        self.message_user(
            request,
            f'{updated} site(s) ont ete active(s) avec succes.',
            messages.SUCCESS
        )
    activate_sites.short_description = "Activer les sites selectionnes"
    
    def deactivate_sites(self, request, queryset):
        """Desactiver les sites selectionnes"""
        updated = queryset.update(is_active=False)
        self.message_user(
            request,
            f'{updated} site(s) ont ete desactive(s) avec succes.',
            messages.SUCCESS
        )
    deactivate_sites.short_description = "Desactiver les sites selectionnes"
    
    def block_sites(self, request, queryset):
        """Bloquer les sites selectionnes"""
        for site in queryset:
            site.is_blocked = True
            site.blocked_by = request.user
            site.save()
        
        self.message_user(
            request,
            f'{queryset.count()} site(s) ont ete bloque(s) avec succes.',
            messages.SUCCESS
        )
    block_sites.short_description = "Bloquer les sites selectionnes"
    
    def unblock_sites(self, request, queryset):
        """Debloquer les sites selectionnes"""
        updated = queryset.update(is_blocked=False, blocked_by=None, block_reason='')
        self.message_user(
            request,
            f'{updated} site(s) ont ete debloque(s) avec succes.',
            messages.SUCCESS
        )
    unblock_sites.short_description = "Debloquer les sites selectionnes"
    
    def get_queryset(self, request):
        """Optimise les requetes avec select_related"""
        return super().get_queryset(request).select_related('tenant')


@admin.register(UserSiteAssignment)
class UserSiteAssignmentAdmin(admin.ModelAdmin):
    list_display = ['user', 'site', 'role', 'session_type', 'is_active', 'is_default', 'created_at']
    list_filter = ['session_type', 'is_active', 'is_default', 'created_at', 'role']
    search_fields = ['user__username', 'site__name', 'role__name']
    ordering = ['-created_at']
    raw_id_fields = ['user', 'site', 'role', 'created_by']
    
    fieldsets = (
        (None, {
            'fields': ('user', 'site', 'role', 'session_type')
        }),
        (_('Configuration'), {
            'fields': ('is_active', 'is_default')
        }),
        (_('Session temporaire'), {
            'fields': ('starts_at', 'ends_at'),
            'classes': ('collapse',)
        }),
        (_('Métadonnées'), {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']
    
    def get_queryset(self, request):
        """Optimise les requêtes avec select_related"""
        return super().get_queryset(request).select_related('user', 'site', 'role', 'created_by')


@admin.register(UserSiteSession)
class UserSiteSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'site', 'session_type', 'starts_at', 'ends_at', 'is_active', 'created_at']
    list_filter = ['session_type', 'is_active', 'starts_at', 'ends_at']
    search_fields = ['user__username', 'site__name']
    ordering = ['-created_at']
    raw_id_fields = ['user', 'site', 'assignment']
    
    fieldsets = (
        (None, {
            'fields': ('user', 'site', 'assignment', 'session_type')
        }),
        (_('Période'), {
            'fields': ('starts_at', 'ends_at')
        }),
        (_('Statut'), {
            'fields': ('is_active',)
        }),
        (_('Informations techniques'), {
            'fields': ('ip_address', 'user_agent'),
            'classes': ('collapse',)
        }),
        (_('Métadonnées'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']
    
    def get_queryset(self, request):
        """Optimise les requêtes avec select_related"""
        return super().get_queryset(request).select_related('user', 'site', 'assignment')


