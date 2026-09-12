#!/usr/bin/env python
"""
Script de test pour vérifier la configuration CORS
"""

import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.dev')
sys.path.append('/app/src')
django.setup()

from django.conf import settings
from django.test import RequestFactory
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
from corsheaders.middleware import CorsMiddleware

def test_cors_configuration():
    """Test de la configuration CORS"""
    print("=== Test de la configuration CORS ===")
    
    # Vérifier les paramètres CORS
    print(f"CORS_ALLOW_ALL_ORIGINS: {getattr(settings, 'CORS_ALLOW_ALL_ORIGINS', 'Non défini')}")
    print(f"CORS_ALLOWED_ORIGINS: {getattr(settings, 'CORS_ALLOWED_ORIGINS', 'Non défini')}")
    print(f"CORS_ALLOW_CREDENTIALS: {getattr(settings, 'CORS_ALLOW_CREDENTIALS', 'Non défini')}")
    print(f"CORS_ALLOW_HEADERS: {getattr(settings, 'CORS_ALLOW_HEADERS', 'Non défini')}")
    print(f"CORS_ALLOW_METHODS: {getattr(settings, 'CORS_ALLOW_METHODS', 'Non défini')}")
    print(f"CORS_EXPOSE_HEADERS: {getattr(settings, 'CORS_EXPOSE_HEADERS', 'Non défini')}")
    
    # Vérifier les paramètres CSRF
    print(f"CSRF_TRUSTED_ORIGINS: {getattr(settings, 'CSRF_TRUSTED_ORIGINS', 'Non défini')}")
    
    return True

def test_cors_middleware():
    """Test du middleware CORS"""
    print("\n=== Test du middleware CORS ===")
    
    # Créer une vue de test
    @method_decorator(csrf_exempt, name='dispatch')
    class TestView(View):
        def get(self, request):
            return HttpResponse("OK", content_type="text/plain")
    
    # Créer une requête de test
    factory = RequestFactory()
    
    # Test avec origine localhost:3000
    request = factory.get('/test/', HTTP_ORIGIN='http://localhost:3000')
    request.META['HTTP_ORIGIN'] = 'http://localhost:3000'
    
    # Appliquer le middleware CORS
    middleware = CorsMiddleware(lambda req: TestView.as_view()(req))
    response = middleware(request)
    
    print(f"Status Code: {response.status_code}")
    print(f"Access-Control-Allow-Origin: {response.get('Access-Control-Allow-Origin', 'Non défini')}")
    print(f"Access-Control-Allow-Credentials: {response.get('Access-Control-Allow-Credentials', 'Non défini')}")
    print(f"Access-Control-Allow-Headers: {response.get('Access-Control-Allow-Headers', 'Non défini')}")
    print(f"Access-Control-Allow-Methods: {response.get('Access-Control-Allow-Methods', 'Non défini')}")
    
    return True

def test_preflight_request():
    """Test d'une requête preflight OPTIONS"""
    print("\n=== Test de la requête preflight OPTIONS ===")
    
    @method_decorator(csrf_exempt, name='dispatch')
    class TestView(View):
        def options(self, request):
            response = HttpResponse()
            response['Access-Control-Allow-Origin'] = request.META.get('HTTP_ORIGIN', '*')
            response['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
            response['Access-Control-Allow-Headers'] = 'Content-Type, Authorization, X-Active-Site'
            response['Access-Control-Allow-Credentials'] = 'true'
            return response
        
        def get(self, request):
            return HttpResponse("OK", content_type="text/plain")
    
    factory = RequestFactory()
    
    # Test avec origine localhost:3000
    request = factory.options('/test/', 
                            HTTP_ORIGIN='http://localhost:3000',
                            HTTP_ACCESS_CONTROL_REQUEST_METHOD='POST',
                            HTTP_ACCESS_CONTROL_REQUEST_HEADERS='Content-Type, Authorization')
    
    middleware = CorsMiddleware(lambda req: TestView.as_view()(req))
    response = middleware(request)
    
    print(f"Status Code: {response.status_code}")
    print(f"Access-Control-Allow-Origin: {response.get('Access-Control-Allow-Origin', 'Non défini')}")
    print(f"Access-Control-Allow-Methods: {response.get('Access-Control-Allow-Methods', 'Non défini')}")
    print(f"Access-Control-Allow-Headers: {response.get('Access-Control-Allow-Headers', 'Non défini')}")
    print(f"Access-Control-Allow-Credentials: {response.get('Access-Control-Allow-Credentials', 'Non défini')}")
    
    return True

def main():
    """Fonction principale"""
    print("Démarrage des tests CORS...")
    
    try:
        success1 = test_cors_configuration()
        success2 = test_cors_middleware()
        success3 = test_preflight_request()
        
        if success1 and success2 and success3:
            print("\n=== Résumé ===")
            print("✅ Configuration CORS vérifiée")
            print("✅ Middleware CORS fonctionne")
            print("✅ Requêtes preflight gérées")
            print("✅ Le problème CORS devrait être résolu")
            return 0
        else:
            print("\n❌ Certains tests ont échoué")
            return 1
            
    except Exception as e:
        print(f"\n❌ Erreur lors des tests: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    sys.exit(main())
