from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import json
import re
from .models import UserSession
from .session_utils import get_client_session_key, get_client_ip
from .serializers import (
    UserSessionSerializer, 
    UserSessionCreateSerializer, 
    UserSessionUpdateSerializer
)
from core.openapi import swagger_fake_queryset

User = get_user_model()


class UserSessionViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des sessions utilisateur"""
    permission_classes = [IsAuthenticated]
    queryset = UserSession.objects.all()
    
    def get_queryset(self):
        """Retourne les sessions actives non expirées de l'utilisateur connecté."""
        fake = swagger_fake_queryset(self, UserSession.objects.all())
        if fake is not None:
            return fake
        return UserSession.objects.filter(
            user=self.request.user,
            is_active=True,
            expires_at__gt=timezone.now(),
        ).order_by('-last_activity')

    def _resolve_current_session(self, request):
        session_key = get_client_session_key(request)
        if not session_key:
            return None, None
        try:
            return UserSession.objects.get(
                session_key=session_key,
                user=request.user,
                is_active=True,
            ), session_key
        except UserSession.DoesNotExist:
            return None, session_key

    def get_serializer_class(self):
        """Retourne le bon serialiseur selon l'action"""
        if self.action == 'create':
            return UserSessionCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return UserSessionUpdateSerializer
        return UserSessionSerializer

    def get_serializer_context(self):
        """Ajoute le request au contexte du serialiseur"""
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

    def list(self, request, *args, **kwargs):
        """Liste toutes les sessions actives de l'utilisateur"""
        UserSession.cleanup_expired_sessions()
        UserSession.deactivate_stale_sessions(hours=72)

        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        _, current_session_key = self._resolve_current_session(request)

        return Response({
            'sessions': serializer.data,
            'total': queryset.count(),
            'current_session_key': current_session_key or '',
        })

    def create(self, request, *args, **kwargs):
        """Crée une nouvelle session ou réactive/met à jour une session existante."""
        try:
            session_key = get_client_session_key(request)
            if not session_key:
                return Response(
                    {'error': 'Identifiant de session client manquant'},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            existing_session = UserSession.objects.filter(
                session_key=session_key,
                user=request.user,
            ).first()

            if existing_session:
                existing_session.is_active = True
                existing_session.expires_at = timezone.now() + timedelta(days=30)
                for field in ('device_name', 'device_type', 'browser', 'os', 'user_agent', 'location'):
                    value = request.data.get(field)
                    if value:
                        setattr(existing_session, field, value)
                existing_session.ip_address = get_client_ip(request)
                existing_session.update_activity()
                existing_session.save()
                serializer = self.get_serializer(existing_session)
                return Response(serializer.data, status=status.HTTP_200_OK)

            payload = request.data.copy()
            payload['session_key'] = session_key
            serializer = self.get_serializer(data=payload)
            if serializer.is_valid():
                session = serializer.save()
                response_serializer = UserSessionSerializer(session, context={'request': request})
                return Response(response_serializer.data, status=status.HTTP_201_CREATED)

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Erreur lors de la creation/mise a jour de la session: {e}", exc_info=True)
            return Response(
                {'error': f'Erreur lors de la creation de la session: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
    
    def destroy(self, request, *args, **kwargs):
        """Termine une session spécifique"""
        session = self.get_object()
        _, current_session_key = self._resolve_current_session(request)

        if current_session_key and session.session_key == current_session_key:
            return Response(
                {'error': 'Vous ne pouvez pas terminer votre session actuelle'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        session.is_active = False
        session.save(update_fields=['is_active'])

        return Response(
            {'message': 'Session terminee avec succes'},
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=['post'])
    def terminate_all_others(self, request):
        """Termine toutes les autres sessions sauf la session actuelle"""
        _, current_session_key = self._resolve_current_session(request)
        if not current_session_key:
            return Response(
                {'error': 'Session actuelle introuvable'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        terminated_count = UserSession.objects.filter(
            user=request.user,
            is_active=True,
        ).exclude(
            session_key=current_session_key,
        ).update(is_active=False)

        return Response({
            'message': f'{terminated_count} session(s) terminee(s) avec succes',
            'terminated_count': terminated_count,
        })

    @action(detail=False, methods=['post'])
    def deactivate_current(self, request):
        """Désactive la session courante (utilisé à la déconnexion)."""
        session, session_key = self._resolve_current_session(request)
        if not session_key:
            return Response({'message': 'Aucune session à désactiver'})

        UserSession.objects.filter(
            user=request.user,
            session_key=session_key,
            is_active=True,
        ).update(is_active=False)

        return Response({'message': 'Session courante désactivée'})

    @action(detail=False, methods=['post'])
    def update_activity(self, request):
        """Met à jour l'activité de la session actuelle"""
        session, session_key = self._resolve_current_session(request)

        if not session and session_key:
            serializer = UserSessionCreateSerializer(
                data={
                    **DeviceDetectionView.detect_device_info(request),
                    'session_key': session_key,
                },
                context={'request': request},
            )
            if serializer.is_valid():
                session = serializer.save()
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        if not session:
            return Response(
                {'error': 'Session non trouvee'},
                status=status.HTTP_404_NOT_FOUND,
            )

        session.expires_at = timezone.now() + timedelta(days=30)
        session.update_activity()
        session.save(update_fields=['expires_at', 'last_activity'])

        return Response({
            'message': 'Activite mise a jour',
            'last_activity': session.last_activity,
            'session_id': str(session.id),
        })

    @action(detail=False, methods=['get'])
    def current_session(self, request):
        """Retourne les informations de la session actuelle"""
        session, _ = self._resolve_current_session(request)
        if not session:
            return Response(
                {'error': 'Session actuelle non trouvee'},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = self.get_serializer(session)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def cleanup_expired(self, request):
        """Nettoie les sessions expirees"""
        cleaned_count = UserSession.cleanup_expired_sessions()
        
        return Response({
            'message': f'{cleaned_count} session(s) expiree(s) nettoyee(s)',
            'cleaned_count': cleaned_count
        })


class DeviceDetectionView:
    """Vue pour detecter les informations de l'appareil"""
    
    @staticmethod
    def detect_device_info(request):
        """Detecte les informations de l'appareil a partir de la requete"""
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        ip_address = get_client_ip(request)
        
        # Detection du type d'appareil
        device_type = 'unknown'
        if re.search(r'(Mobile|Android|iPhone|iPad)', user_agent, re.IGNORECASE):
            if re.search(r'(iPad|Tablet)', user_agent, re.IGNORECASE):
                device_type = 'tablet'
            else:
                device_type = 'mobile'
        elif re.search(r'(Windows|Mac|Linux)', user_agent, re.IGNORECASE):
            device_type = 'desktop'
        
        # Detection du navigateur
        browser = 'Unknown'
        if re.search(r'Chrome', user_agent, re.IGNORECASE):
            browser = 'Chrome'
        elif re.search(r'Firefox', user_agent, re.IGNORECASE):
            browser = 'Firefox'
        elif re.search(r'Safari', user_agent, re.IGNORECASE):
            browser = 'Safari'
        elif re.search(r'Edge', user_agent, re.IGNORECASE):
            browser = 'Edge'
        
        # Detection de l'OS
        os_name = 'Unknown'
        if re.search(r'Windows', user_agent, re.IGNORECASE):
            os_name = 'Windows'
        elif re.search(r'Mac OS', user_agent, re.IGNORECASE):
            os_name = 'macOS'
        elif re.search(r'Linux', user_agent, re.IGNORECASE):
            os_name = 'Linux'
        elif re.search(r'Android', user_agent, re.IGNORECASE):
            os_name = 'Android'
        elif re.search(r'iPhone|iPad', user_agent, re.IGNORECASE):
            os_name = 'iOS'
        
        # Generation du nom d'appareil
        device_name = f"{os_name} - {browser}"
        if device_type == 'mobile':
            device_name = f"Mobile ({os_name})"
        elif device_type == 'tablet':
            device_name = f"Tablette ({os_name})"
        
        return {
            'device_type': device_type,
            'device_name': device_name,
            'browser': browser,
            'os': os_name,
            'ip_address': ip_address,
            'user_agent': user_agent,
            'location': ''
        }


@csrf_exempt
def device_info_api(request):
    """API endpoint pour obtenir les informations de l'appareil"""
    if request.method == 'POST':
        device_info = DeviceDetectionView.detect_device_info(request)
        return JsonResponse(device_info)
    
    return JsonResponse({'error': 'Methode non autorisee'}, status=405)