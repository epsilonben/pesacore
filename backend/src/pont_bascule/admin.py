from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.urls import reverse
from .models import PontBascule
from django.core.exceptions import ValidationError


@admin.register(PontBascule)
class PontBasculeAdmin(admin.ModelAdmin):
    """Administration des ponts bascule"""
    
    list_display = [
        'code', 'name', 'tenant', 'site', 'status', 'is_default',
        'location', 'created_at'
    ]
    
    list_filter = [
        'status', 'is_default', 'tenant', 'site', 'created_at',
        'scale_unit', 'agent_installation_status', 'agent_network_status'
    ]
    
    search_fields = [
        'code', 'name', 'location', 'description', 'tenant__name', 'site__name'
    ]
    
    readonly_fields = [
        'code', 'api_secret_key', 'created_at', 'updated_at', 'created_by', 'updated_by'
    ]
    
    # Actions personnalisees
    actions = ['activate_ponts', 'deactivate_ponts', 'set_maintenance', 'reset_api_keys']
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('name', 'code', 'tenant', 'site', 'location', 'description')
        }),
        ('Statut et configuration', {
            'fields': ('status', 'is_default', 'ws_url', 'port')
        }),
        ('Configuration de la balance', {
            'fields': ('scale_unit', 'scale_precision', 'stability_threshold')
        }),
        ('Configuration de reconnexion', {
            'fields': ('reconnect_enabled', 'reconnect_max_attempts', 'reconnect_delay')
        }),
        ('Configuration reseau', {
            'fields': ('network_ip_address', 'network_subnet', 'network_gateway', 'network_dns')
        }),
        ('Informations de l\'agent', {
            'fields': (
                'agent_local_ip', 'agent_mac_address', 'agent_hostname', 'agent_os_info',
                'agent_installation_status', 'agent_network_status', 'agent_service_status'
            ),
            'classes': ('collapse',)
        }),
        ('Configuration avancée de l\'agent', {
            'fields': (
                'agent_platform', 'agent_python_version', 'agent_version',
                'agent_log_level', 'agent_heartbeat_interval', 'agent_max_retries'
            ),
            'classes': ('collapse',)
        }),
        ('Securite', {
            'fields': ('api_key', 'api_secret_key', 'allowed_origins', 'require_authentication')
        }),
        ('Calibration', {
            'fields': ('last_calibration', 'next_calibration')
        }),
        ('Audit', {
            'fields': ('created_by', 'updated_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        """Sauvegarde le modele avec l'utilisateur actuel"""
        if not change:  # Nouvelle instance
            obj.created_by = request.user
        obj.updated_by = request.user
        super().save_model(request, obj, form, change)
    
    def get_queryset(self, request):
        """Optimise les requetes avec select_related"""
        return super().get_queryset(request).select_related('tenant', 'site')
    
    def has_delete_permission(self, request, obj=None):
        """Empeche la suppression des ponts bascule actifs"""
        if obj and obj.status == 'active':
            return False
        return super().has_delete_permission(request, obj)
    
    # Actions personnalisees
    def activate_ponts(self, request, queryset):
        """Activer les ponts bascule selectionnes"""
        updated = queryset.update(status='active')
        self.message_user(
            request,
            f'{updated} pont(s) bascule ont ete active(s) avec succes.',
            messages.SUCCESS
        )
    activate_ponts.short_description = "Activer les ponts bascule selectionnes"
    
    def deactivate_ponts(self, request, queryset):
        """Desactiver les ponts bascule selectionnes"""
        updated = queryset.update(status='inactive')
        self.message_user(
            request,
            f'{updated} pont(s) bascule ont ete desactive(s) avec succes.',
            messages.SUCCESS
        )
    deactivate_ponts.short_description = "Desactiver les ponts bascule selectionnes"
    
    def set_maintenance(self, request, queryset):
        """Mettre les ponts bascule en maintenance"""
        updated = queryset.update(status='maintenance')
        self.message_user(
            request,
            f'{updated} pont(s) bascule ont ete mis en maintenance.',
            messages.SUCCESS
        )
    set_maintenance.short_description = "Mettre en maintenance"
    
    def reset_api_keys(self, request, queryset):
        """Reinitialiser les cles API des ponts bascule selectionnes"""
        for pont in queryset:
            pont.reset_api_secret_key()
            pont.save()
        
        self.message_user(
            request,
            f'Les cles API de {queryset.count()} pont(s) bascule ont ete reinitialisees.',
            messages.SUCCESS
        )
    reset_api_keys.short_description = "Reinitialiser les cles API"
    
    # Personnalisation de l'affichage
    def get_list_display(self, request):
        """Personnalise l'affichage selon les permissions"""
        list_display = list(super().get_list_display(request))
        if not request.user.is_superuser:
            # Masquer certains champs pour les utilisateurs non-superuser
            if 'api_secret_key' in list_display:
                list_display.remove('api_secret_key')
        return list_display
    
    def get_fieldsets(self, request, obj=None):
        """Personnalise les fieldsets selon les permissions"""
        fieldsets = list(super().get_fieldsets(request, obj))
        if not request.user.is_superuser:
            # Masquer la section securite pour les utilisateurs non-superuser
            fieldsets = [f for f in fieldsets if f[0] != 'Securite']
        return fieldsets
    
    # Validation personnalisee
    def clean(self):
        """Validation personnalisee du modele"""
        cleaned_data = super().clean()
        
        # Verifier que le port est dans la plage valide
        if 'port' in cleaned_data and cleaned_data['port']:
            port = cleaned_data['port']
            if port < 1 or port > 65535:
                raise ValidationError({
                    'port': 'Le port doit etre compris entre 1 et 65535.'
                })
        
        # Verifier que la precision est valide
        if 'scale_precision' in cleaned_data and cleaned_data['scale_precision']:
            precision = cleaned_data['scale_precision']
            if precision < 0 or precision > 6:
                raise ValidationError({
                    'scale_precision': 'La precision doit etre comprise entre 0 et 6.'
                })
        
        return cleaned_data
