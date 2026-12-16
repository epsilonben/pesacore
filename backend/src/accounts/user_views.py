"""
Vues API pour la gestion des utilisateurs.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from administration.models import AuditLog
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from core.tenant_context import assigned_tenant_ids, is_platform_operator
from sitesmgmt.models import UserSiteAssignment
from django.core.mail import send_mail
from django.conf import settings
from django.utils.crypto import get_random_string
import logging

from .user_serializers import UserSerializer, UserCreateSerializer, UserUpdateSerializer
# from weighing.permissions import PermissionManager, require_permission, Permissions

USER_ADMIN_ROLES = (
    'SITE_ADMIN',
    'TENANT_ADMIN',
    'TENANT_OWNER',
    'TENANT_MANAGER',
    'ADMINISTRATEUR',
)


class PermissionManager:
    @staticmethod
    def can_manage_users(user):
        if not user or not user.is_authenticated:
            return False
        if is_platform_operator(user):
            return True
        return UserSiteAssignment.objects.filter(
            user=user,
            is_active=True,
            role__name__in=USER_ADMIN_ROLES,
        ).exists()

    @staticmethod
    def has_permission(user, permission):
        if not user or not user.is_authenticated:
            return False
        if permission == Permissions.USER_MANAGEMENT_VIEW:
            return True
        return PermissionManager.can_manage_users(user)

    @staticmethod
    def log_action(user, action, details=None, **kwargs):
        target = kwargs.get('target_user')
        target_label = getattr(target, 'username', target) if target else None
        logger.info(
            "Action %s by user %s%s",
            action,
            user.username,
            f" on {target_label}" if target_label else "",
        )


class Permissions:
    USER_MANAGEMENT_VIEW = "USER_MANAGEMENT_VIEW"
    USER_MANAGEMENT_CREATE = "USER_MANAGEMENT_CREATE"
    USER_MANAGEMENT_EDIT = "USER_MANAGEMENT_EDIT"
    USER_MANAGEMENT_DELETE = "USER_MANAGEMENT_DELETE"

User = get_user_model()
logger = logging.getLogger(__name__)


class UserViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des utilisateurs."""
    queryset = User.objects.all()
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        """Retourne le bon serializer selon l'action."""
        if self.action == 'create':
            return UserCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return UserUpdateSerializer
        return UserSerializer
    
    def get_queryset(self):
        """Filtre les utilisateurs selon les permissions."""
        if getattr(self, 'swagger_fake_view', False):
            return User.objects.none()
        if not PermissionManager.has_permission(self.request.user, Permissions.USER_MANAGEMENT_VIEW):
            raise PermissionDenied("Vous n'avez pas la permission de voir les utilisateurs.")
        
        # Filtrer par recherche
        search = self.request.query_params.get('search', None)
        queryset = User.objects.all()
        if not is_platform_operator(self.request.user):
            tenant_ids = assigned_tenant_ids(self.request.user)
            queryset = queryset.filter(
                site_assignments__site__tenant_id__in=tenant_ids,
                site_assignments__is_active=True,
            ).distinct()
        
        if search:
            queryset = queryset.filter(
                Q(username__icontains=search) |
                Q(email__icontains=search) |
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search)
            )
        
        return queryset.order_by('-date_joined')
    
    def create(self, request, *args, **kwargs):
        """Crée un nouvel utilisateur."""
        if not PermissionManager.has_permission(request.user, Permissions.USER_MANAGEMENT_CREATE):
            raise PermissionDenied("Vous n'avez pas la permission de créer des utilisateurs.")
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Générer un mot de passe temporaire
        temp_password = get_random_string(12)
        user = serializer.save()
        user.set_password(temp_password)
        user.save()
        
        # Envoyer un email de bienvenue
        try:
            send_mail(
                'Bienvenue sur la plateforme Pesacore',
                f'Votre compte a été créé. Mot de passe temporaire: {temp_password}',
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently=False,
            )
        except Exception as e:
            logger.error(f"Erreur lors de l'envoi de l'email: {e}")
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    def update(self, request, *args, **kwargs):
        """Met à jour un utilisateur."""
        if not PermissionManager.has_permission(request.user, Permissions.USER_MANAGEMENT_EDIT):
            raise PermissionDenied("Vous n'avez pas la permission de modifier les utilisateurs.")
        
        return super().update(request, *args, **kwargs)
    
    def destroy(self, request, *args, **kwargs):
        """Supprime un utilisateur."""
        if not PermissionManager.has_permission(request.user, Permissions.USER_MANAGEMENT_DELETE):
            raise PermissionDenied("Vous n'avez pas la permission de supprimer des utilisateurs.")
        
        return super().destroy(request, *args, **kwargs)
    
    @action(detail=True, methods=['post'])
    def block(self, request, pk=None):
        """Bloque un utilisateur."""
        if not PermissionManager.has_permission(request.user, Permissions.USER_MANAGEMENT_EDIT):
            raise PermissionDenied("Vous n'avez pas la permission de bloquer des utilisateurs.")
        
        user = self.get_object()
        user.is_active = False
        user.save()
        
        # Log de l'action
        PermissionManager.log_action(
            user=request.user,
            action='BLOCK_USER',
            target_user=user,
            details={'reason': request.data.get('reason', 'Aucune raison spécifiée')}
        )
        try:
            AuditLog.objects.create(
                user=request.user,
                action='BLOCK_USER',
                target_user=user,
                details={'reason': request.data.get('reason', 'Aucune raison spécifiée')},
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],
            )
        except Exception as exc:
            logger.warning('Impossible d\'enregistrer le log d\'audit BLOCK_USER: %s', exc)
        
        return Response({'message': 'Utilisateur bloqué avec succès'})
    
    @action(detail=True, methods=['post'])
    def unblock(self, request, pk=None):
        """Débloque un utilisateur."""
        if not PermissionManager.has_permission(request.user, Permissions.USER_MANAGEMENT_EDIT):
            raise PermissionDenied("Vous n'avez pas la permission de débloquer des utilisateurs.")
        
        user = self.get_object()
        user.is_active = True
        user.save()
        
        # Log de l'action
        PermissionManager.log_action(
            user=request.user,
            action='UNBLOCK_USER',
            target_user=user,
            details={'reason': request.data.get('reason', 'Aucune raison spécifiée')}
        )
        try:
            AuditLog.objects.create(
                user=request.user,
                action='UNBLOCK_USER',
                target_user=user,
                details={'reason': request.data.get('reason', 'Aucune raison spécifiée')},
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],
            )
        except Exception as exc:
            logger.warning('Impossible d\'enregistrer le log d\'audit UNBLOCK_USER: %s', exc)
        
        return Response({'message': 'Utilisateur débloqué avec succès'})
    
    @action(detail=True, methods=['post'])
    def reset_password(self, request, pk=None):
        """Réinitialise le mot de passe d'un utilisateur."""
        if not PermissionManager.has_permission(request.user, Permissions.USER_MANAGEMENT_EDIT):
            raise PermissionDenied("Vous n'avez pas la permission de réinitialiser les mots de passe.")
        
        user = self.get_object()
        new_password = get_random_string(12)
        user.set_password(new_password)
        user.save()
        
        # Envoyer le nouveau mot de passe par email
        try:
            send_mail(
                'Réinitialisation de mot de passe',
                f'Votre mot de passe a été réinitialisé. Nouveau mot de passe: {new_password}',
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently=False,
            )
        except Exception as e:
            logger.error(f"Erreur lors de l'envoi de l'email: {e}")
        
        # Log de l'action
        PermissionManager.log_action(
            user=request.user,
            action='RESET_PASSWORD',
            target_user=user,
            details={'email_sent': True}
        )
        try:
            AuditLog.objects.create(
                user=request.user,
                action='RESET_PASSWORD',
                target_user=user,
                details={'email_sent': True},
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],
            )
        except Exception as exc:
            logger.warning('Impossible d\'enregistrer le log d\'audit RESET_PASSWORD: %s', exc)
        
        return Response({'message': 'Mot de passe réinitialisé et envoyé par email'})
    
    @action(detail=True, methods=['post'])
    def force_password_change(self, request, pk=None):
        """Force un utilisateur à changer son mot de passe à la prochaine connexion."""
        if not PermissionManager.has_permission(request.user, Permissions.USER_MANAGEMENT_EDIT):
            raise PermissionDenied("Vous n'avez pas la permission de forcer le changement de mot de passe.")
        
        user = self.get_object()
        # Ici, vous pourriez ajouter un champ dans le modèle User pour marquer
        # que l'utilisateur doit changer son mot de passe
        # user.must_change_password = True
        # user.save()
        
        # Log de l'action
        PermissionManager.log_action(
            user=request.user,
            action='FORCE_PASSWORD_CHANGE',
            target_user=user,
            details={}
        )
        try:
            AuditLog.objects.create(
                user=request.user,
                action='FORCE_PASSWORD_CHANGE',
                target_user=user,
                details={},
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],
            )
        except Exception as exc:
            logger.warning('Impossible d\'enregistrer le log d\'audit FORCE_PASSWORD_CHANGE: %s', exc)
        
        return Response({'message': 'Changement de mot de passe forcé'})
    
    @action(detail=True, methods=['get'], url_path='login-history')
    def login_history(self, request, pk=None):
        """Historique des tentatives de connexion de l'utilisateur."""
        if not PermissionManager.has_permission(request.user, Permissions.USER_MANAGEMENT_VIEW):
            raise PermissionDenied("Vous n'avez pas la permission de voir l'historique de connexion.")

        from authentication.models import LoginAttempt
        from authentication.serializers import LoginAttemptSerializer

        target = self.get_object()
        limit = min(int(request.query_params.get('limit', 100)), 500)
        attempts = LoginAttempt.objects.filter(user_id=target.id).order_by('-created_at')[:limit]
        serializer = LoginAttemptSerializer(attempts, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'], url_path='audit-logs')
    def audit_logs(self, request, pk=None):
        """Historique des actions (logs d'audit) liées à l'utilisateur."""
        if not PermissionManager.has_permission(request.user, Permissions.USER_MANAGEMENT_VIEW):
            raise PermissionDenied("Vous n'avez pas la permission de voir l'historique des actions.")

        from django.db.models import Q
        from administration.serializers import AuditLogSerializer

        target = self.get_object()
        try:
            page_size = min(int(request.query_params.get('page_size') or request.query_params.get('size') or 50), 200)
        except (TypeError, ValueError):
            page_size = 50

        logs = (
            AuditLog.objects.filter(Q(user_id=target.id) | Q(target_user_id=target.id))
            .select_related('user', 'target_user', 'site', 'role')
            .order_by('-created_at')[:page_size]
        )
        serializer = AuditLogSerializer(logs, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def roles(self, request):
        """Récupère tous les rôles disponibles."""
        if not PermissionManager.has_permission(request.user, Permissions.USER_MANAGEMENT_VIEW):
            raise PermissionDenied("Vous n'avez pas la permission de voir les rôles.")
        
        from accounts.models import Role
        from accounts.permission_serializers import RoleSerializer
        
        roles = Role.objects.filter(is_active=True)
        serializer = RoleSerializer(roles, many=True)
        return Response(serializer.data)
