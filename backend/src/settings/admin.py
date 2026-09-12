from django.contrib import admin
from django.utils.html import format_html
from .models import PbSettings


@admin.register(PbSettings)
class PbSettingsAdmin(admin.ModelAdmin):
    """
    Administration des parametres PbSettings
    """
    list_display = [
        'setting_name', 
        'get_json_value_preview', 
        'autoload', 
        'updated_at'
    ]
    list_filter = ['autoload', 'created_at', 'updated_at']
    search_fields = ['setting_name', 'setting_value']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['setting_name']
    
    fieldsets = (
        ('Informations generales', {
            'fields': ('id', 'setting_name', 'autoload')
        }),
        ('Valeur', {
            'fields': ('setting_value', 'get_json_value_preview')
        }),
        ('Metadonnees', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_json_value_preview(self, obj):
        """
        Affiche un apercu de la valeur JSON
        """
        try:
            json_value = obj.get_json_value()
            if isinstance(json_value, (dict, list)):
                import json
                preview = json.dumps(json_value, ensure_ascii=False, indent=2)
                if len(preview) > 200:
                    preview = preview[:200] + "..."
                return format_html('<pre style="max-height: 200px; overflow-y: auto;">{}</pre>', preview)
            else:
                return str(json_value)[:100] + ("..." if len(str(json_value)) > 100 else "")
        except Exception as e:
            return format_html('<span style="color: red;">Erreur: {}</span>', str(e))
    
    get_json_value_preview.short_description = 'Aperçu de la valeur'
    get_json_value_preview.admin_order_field = 'setting_value'

    def has_add_permission(self, request):
        """
        Permet l'ajout de nouveaux parametres
        """
        return True

    def has_change_permission(self, request, obj=None):
        """
        Permet la modification des parametres
        """
        return True

    def has_delete_permission(self, request, obj=None):
        """
        Permet la suppression des parametres
        """
        return True
