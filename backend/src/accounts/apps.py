"""
Accounts app configuration.
"""
from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'
    verbose_name = 'Gestion des utilisateurs'
    
    def ready(self):
        """
        Import signals when app is ready.
        """
        try:
            import accounts.signals
        except ImportError:
            pass
