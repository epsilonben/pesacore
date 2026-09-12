"""
URLs pour la gestion des permissions et rôles.
Redirigé vers accounts.permission_urls pour maintenir la compatibilité.
"""
from django.urls import path, include

# Redirection vers les URLs dans accounts
urlpatterns = [
    path('', include('accounts.permission_urls')),
]
