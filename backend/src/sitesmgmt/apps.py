"""
Sites management app configuration.
"""
from django.apps import AppConfig


class SitesmgmtConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'sitesmgmt'
    verbose_name = 'Gestion des sites'
