"""
URLs ultra-minimales pour les tests Django - SANS admin
"""

from django.urls import path
from django.http import JsonResponse

def cors_test(request):
    """Endpoint de test CORS simple"""
    return JsonResponse({
        'message': 'CORS test successful - Ultra minimal config',
        'cors_working': True,
        'status': 'ok'
    })

def health_check(request):
    """Endpoint de santé simple"""
    return JsonResponse({
        'status': 'healthy',
        'message': 'Django ultra minimal config working - NO MIGRATIONS'
    })

def ping(request):
    """Endpoint ping simple"""
    return JsonResponse({
        'pong': True,
        'message': 'Server is responding'
    })

urlpatterns = [
    # Test endpoints
    path('api/cors-test/', cors_test, name='cors-test'),
    path('api/health/', health_check, name='health'),
    path('health/', health_check, name='health-root'),
    path('ping/', ping, name='ping'),
    path('', ping, name='root'),
]
