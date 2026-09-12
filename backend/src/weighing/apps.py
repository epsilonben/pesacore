"""
Weighing app configuration.
"""
from django.apps import AppConfig


class WeighingConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'weighing'
    verbose_name = 'Gestion des pesees'
    
    def ready(self):
        """Enregistrer les signaux quand l'app est prête."""
        import weighing.signals