"""
Vues pour le système de notifications.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from django.utils import timezone
from .models import RealTimeNotification, NotificationTemplate, NotificationPreference
from .serializers import (
    NotificationSerializer, NotificationCreateSerializer,
    NotificationTemplateSerializer, NotificationPreferenceSerializer
)
from core.openapi import swagger_fake_queryset

class NotificationViewSet(viewsets.ModelViewSet):
    """ViewSet pour les notifications."""
    
    queryset = RealTimeNotification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Retourne les notifications de l'utilisateur connecté."""
        fake = swagger_fake_queryset(self, RealTimeNotification.objects.all())
        if fake is not None:
            return fake
        queryset = RealTimeNotification.objects.filter(user=self.request.user)
        
        # Filtres
        unread_only = self.request.query_params.get('unread_only', 'false').lower() == 'true'
        notification_type = self.request.query_params.get('type')
        
        if unread_only:
            queryset = queryset.filter(read=False)
        
        if notification_type:
            queryset = queryset.filter(type=notification_type)
        
        return queryset.order_by('-created_at')
    
    def get_serializer_class(self):
        """Retourne le serializer approprié selon l'action."""
        if self.action == 'create':
            return NotificationCreateSerializer
        return NotificationSerializer
    
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Marque une notification comme lue."""
        notification = self.get_object()
        notification.mark_as_read()
        return Response({'status': 'marked as read'})
    
    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        """Marque toutes les notifications comme lues."""
        updated_count = RealTimeNotification.objects.filter(
            user=request.user,
            read=False
        ).update(
            read=True,
            read_at=timezone.now()
        )
        return Response({'status': 'marked as read', 'count': updated_count})
    
    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """Retourne le nombre de notifications non lues."""
        count = RealTimeNotification.objects.filter(
            user=request.user,
            read=False
        ).count()
        return Response({'count': count})
    
    @action(detail=False, methods=['post'])
    def test(self, request):
        """Crée une notification de test (pour le développement)."""
        serializer = NotificationCreateSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            notification = serializer.save()
            return Response(NotificationSerializer(notification).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class NotificationTemplateViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet pour les templates de notifications (lecture seule)."""
    
    queryset = NotificationTemplate.objects.filter(is_active=True)
    serializer_class = NotificationTemplateSerializer
    permission_classes = [IsAuthenticated]

class NotificationPreferenceViewSet(viewsets.ModelViewSet):
    """ViewSet pour les préférences de notification."""
    
    queryset = NotificationPreference.objects.all()
    serializer_class = NotificationPreferenceSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Retourne les préférences de l'utilisateur connecté."""
        fake = swagger_fake_queryset(self, NotificationPreference.objects.all())
        if fake is not None:
            return fake
        return NotificationPreference.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        """Crée les préférences pour l'utilisateur connecté."""
        serializer.save(user=self.request.user)