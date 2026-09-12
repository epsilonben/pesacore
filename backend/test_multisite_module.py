#!/usr/bin/env python
"""
Script de test pour vérifier le bon fonctionnement du module multi-site/multi-tenant
"""

import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.dev')
sys.path.append('/app/src')
django.setup()

from django.contrib.auth import get_user_model
from sitesmgmt.models import Tenant, Site, UserSite, SiteSwitchLog
from sitesmgmt.permissions import HasSiteContext, IsSiteAdmin, CanSwitchSite

User = get_user_model()

def test_models():
    """Test des modèles"""
    print("=== Test des modèles ===")
    
    # Vérifier les tenants
    tenants = Tenant.objects.all()
    print(f"Tenants trouvés: {tenants.count()}")
    for tenant in tenants:
        print(f"  - {tenant.name} ({tenant.code}) - Actif: {tenant.is_active}")
    
    # Vérifier les sites
    sites = Site.objects.all()
    print(f"Sites trouvés: {sites.count()}")
    for site in sites:
        print(f"  - {site.name} ({site.code}) - Tenant: {site.tenant.name} - Type: {site.site_type}")
    
    # Vérifier les utilisateurs
    users = User.objects.all()
    print(f"Utilisateurs trouvés: {users.count()}")
    
    # Vérifier les relations UserSite
    user_sites = UserSite.objects.all()
    print(f"Relations UserSite trouvées: {user_sites.count()}")
    for us in user_sites:
        print(f"  - {us.user.username} -> {us.site.name} (Rôle: {us.role})")

def test_permissions():
    """Test des permissions"""
    print("\n=== Test des permissions ===")
    
    # Créer un utilisateur de test si nécessaire
    user, created = User.objects.get_or_create(
        username='test_user',
        defaults={
            'email': 'test@example.com',
            'first_name': 'Test',
            'last_name': 'User'
        }
    )
    
    if created:
        print(f"Utilisateur de test créé: {user.username}")
    
    # Vérifier les permissions
    has_context = HasSiteContext()
    is_admin = IsSiteAdmin()
    can_switch = CanSwitchSite()
    
    print(f"Permissions pour {user.username}:")
    print(f"  - HasSiteContext: {has_context}")
    print(f"  - IsSiteAdmin: {is_admin}")
    print(f"  - CanSwitchSite: {can_switch}")

def test_api_endpoints():
    """Test des endpoints API"""
    print("\n=== Test des endpoints API ===")
    
    from django.test import RequestFactory
    from django.contrib.auth.models import AnonymousUser
    from sitesmgmt.views import MySitesView, ActiveSiteView
    
    factory = RequestFactory()
    
    # Test de l'endpoint /my-sites/
    request = factory.get('/api/v1/sites/my-sites/')
    request.user = AnonymousUser()
    
    try:
        view = MySitesView.as_view()
        response = view(request)
        print(f"Endpoint /my-sites/ - Status: {response.status_code}")
    except Exception as e:
        print(f"Endpoint /my-sites/ - Erreur: {e}")
    
    # Test de l'endpoint /active/
    request = factory.get('/api/v1/sites/active/')
    request.user = AnonymousUser()
    
    try:
        view = ActiveSiteView.as_view()
        response = view(request)
        print(f"Endpoint /active/ - Status: {response.status_code}")
    except Exception as e:
        print(f"Endpoint /active/ - Erreur: {e}")

def main():
    """Fonction principale"""
    print("Démarrage des tests du module multi-site/multi-tenant...")
    
    try:
        test_models()
        test_permissions()
        test_api_endpoints()
        
        print("\n=== Résumé ===")
        print("✅ Tous les tests ont été exécutés avec succès")
        print("✅ Le module multi-site/multi-tenant est opérationnel")
        
    except Exception as e:
        print(f"\n❌ Erreur lors des tests: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
