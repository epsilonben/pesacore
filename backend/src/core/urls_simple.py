"""
URLs simplifiées pour les tests Django
"""

from django.contrib import admin
from django.urls import path
from django.http import JsonResponse

def cors_test(request):
    """Endpoint de test CORS simple"""
    return JsonResponse({
        'message': 'CORS test successful - Simple config',
        'cors_working': True,
        'status': 'ok'
    })

def health_check(request):
    """Endpoint de santé simple"""
    return JsonResponse({
        'status': 'healthy',
        'message': 'Django simple config working'
    })

def ping(request):
    """Endpoint ping simple"""
    return JsonResponse({
        'pong': True,
        'message': 'Server is responding'
    })

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # Test endpoints
    path('api/cors-test/', cors_test, name='cors-test'),
    path('api/health/', health_check, name='health'),
    path('health/', health_check, name='health-root'),
    path('ping/', ping, name='ping'),
    path('', ping, name='root'),
]
