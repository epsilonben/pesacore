"""
Core views for Pesacore API.
"""
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from django.utils import timezone


@api_view(['GET', 'POST', 'OPTIONS'])
@permission_classes([AllowAny])
def cors_test(request):
    """
    Endpoint de test pour verifier la configuration CORS
    """
    if request.method == 'OPTIONS':
        # Gerer la requete preflight
        response = Response(status=status.HTTP_200_OK)
        response['Access-Control-Allow-Origin'] = request.META.get('HTTP_ORIGIN', '*')
        response['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
        response['Access-Control-Allow-Headers'] = 'Content-Type, Authorization, X-Active-Site'
        response['Access-Control-Allow-Credentials'] = 'true'
        return response
    
    return Response({
        'message': 'CORS test successful',
        'method': request.method,
        'origin': request.META.get('HTTP_ORIGIN', 'No origin'),
        'headers': dict(request.headers),
        'cors_working': True
    })

@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """
    Endpoint de verification de sante de l'API
    """
    return Response({
        'status': 'healthy',
        'message': 'Pont Bascule API is running',
        'timestamp': timezone.now().isoformat()
    })


class HealthCheckView(APIView):
    """
    Health check view class.
    """
    permission_classes = [AllowAny]
    
    def get(self, request):
        """
        Health check endpoint for monitoring.
        """
        return Response(
            {
                'status': 'healthy',
                'service': 'Pesacore API',
                'version': '1.0.0'
            },
            status=status.HTTP_200_OK
        ) 