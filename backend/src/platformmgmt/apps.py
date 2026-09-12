"""
Configuration de l'application platform.
"""
from django.apps import AppConfig


class PlatformConfig(AppConfig):
    """
    Configuration de l'application platform.
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'platformmgmt'
    verbose_name = 'Gestion de la Plateforme'
    
    def ready(self):
        """
        Initialisation de l'application.
        """
        # Importer les signaux
        from . import signals
