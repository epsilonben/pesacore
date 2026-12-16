from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.db import transaction, models
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from .models import AuditLog, UserSession, WelcomeEmail
from sitesmgmt.models import UserSiteAssignment, UserSiteSession
from core.tenant_context import assigned_tenant_ids, is_platform_operator
from core.openapi import swagger_fake_queryset
from .serializers import (
    UserSiteAssignmentSerializer, UserSiteSessionSerializer,
    AuditLogSerializer, AssignSiteRequestSerializer, AssignSiteResponseSerializer,
    UserSessionSerializer, UserSessionUpdateSerializer, WelcomeEmailSerializer,
    WelcomeEmailSendSerializer, SessionPermissionSerializer, SessionSummarySerializer,
    ResetPasswordSerializer
)
from drf_spectacular.utils import extend_schema
from core.openapi import ApiEnvelopeSerializer, EmptySerializer

User = get_user_model()


def _can_read_user_scope(request, user_id):
    if not request.user.is_authenticated:
        return False
    if is_platform_operator(request.user) or request.user.is_staff:
        return True
    if str(request.user.id) == str(user_id):
        return True
    target = User.objects.filter(id=user_id).first()
    if target is None:
        return False
    actor_tenants = set(
        UserSiteAssignment.objects.filter(
            user=request.user, is_active=True, role__name='SITE_ADMIN'
        ).values_list('site__tenant_id', flat=True)
    )
    return bool(actor_tenants.intersection(assigned_tenant_ids(target)))


def _can_manage_site_assignment(request, site):
    if is_platform_operator(request.user) or request.user.is_staff:
        return True
    if site is None:
        return False
    return UserSiteAssignment.objects.filter(
        user=request.user,
        site=site,
        is_active=True,
        role__name='SITE_ADMIN',
    ).exists()


class UserSiteAssignmentViewSet(viewsets.ModelViewSet):
    """ViewSet unifie pour la gestion des assignations utilisateur-site"""
    serializer_class = UserSiteAssignmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Recuperer les assignations de l'utilisateur specifie"""
        fake = swagger_fake_queryset(self, UserSiteAssignment.objects.all())
        if fake is not None:
            return fake
        user_id = self.kwargs.get('user_id')
        if user_id and _can_read_user_scope(self.request, user_id):
            qs = UserSiteAssignment.objects.filter(
                user_id=user_id, 
                is_active=True
            ).select_related('site', 'role', 'user')
            if not (is_platform_operator(self.request.user) or self.request.user.is_staff):
                qs = qs.filter(site__tenant_id__in=assigned_tenant_ids(self.request.user))
            return qs
        return UserSiteAssignment.objects.none()
    
    def create(self, request, *args, **kwargs):
        """Creer une nouvelle assignation (remplace assign_site)"""
        try:
            user_id = self.kwargs.get('user_id')
            user = get_object_or_404(User, id=user_id)
            
            # Ajouter l'utilisateur aux donnees de la requete
            request_data = request.data.copy()
            request_data['user'] = user.id
            
            # Valider les donnees de la requete
            serializer = self.get_serializer(data=request_data)
            if not serializer.is_valid():
                return Response({
                    'success': False,
                    'message': 'Donnees invalides',
                    'errors': serializer.errors
                }, status=status.HTTP_400_BAD_REQUEST)
            
            data = serializer.validated_data
            if not _can_manage_site_assignment(request, data.get('site')):
                return Response({
                    'success': False,
                    'message': 'Vous ne pouvez pas assigner cet utilisateur à ce site'
                }, status=status.HTTP_403_FORBIDDEN)
            
            # Verifier si l'assignation existe deja
            existing_assignment = UserSiteAssignment.objects.filter(
                user=user,
                site=data['site'],
                role=data['role'],
                is_active=True
            ).first()
            
            if existing_assignment:
                return Response({
                    'success': False,
                    'message': 'L\'utilisateur a déjà accès à ce site avec ce rôle'
                }, status=status.HTTP_409_CONFLICT)
            
            # Creer l'assignation
            with transaction.atomic():
                assignment = UserSiteAssignment.objects.create(
                    user=user,
                    site=data['site'],
                    role=data['role'],
                    session_type=data.get('session_type', 'PERMANENTE'),
                    starts_at=data.get('starts_at'),
                    ends_at=data.get('ends_at'),
                    is_default=data.get('is_default', False),
                    created_by=request.user
                )
                
                # Creer une session si c'est temporaire
                session = None
                if data.get('session_type') == 'TEMPORAIRE':
                    session = UserSiteSession.objects.create(
                        user=user,
                        site=data['site'],
                        assignment=assignment,
                        session_type=data['session_type'],
                        starts_at=data['starts_at'],
                        ends_at=data['ends_at'],
                        ip_address=self.get_client_ip(request),
                        user_agent=request.META.get('HTTP_USER_AGENT', '')
                    )
                
                # Creer un log d'audit
                AuditLog.objects.create(
                    user=request.user,
                    action='ASSIGN_SITE',
                    target_user=user,
                    site=data['site'],
                    role=data['role'],
                    details={
                        'session_type': data.get('session_type', 'PERMANENTE'),
                        'starts_at': data.get('starts_at'),
                        'ends_at': data.get('ends_at'),
                        'is_default': data.get('is_default', False)
                    },
                    ip_address=self.get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', '')
                )
            
            # Serialiser la reponse
            response_data = {
                'success': True,
                'message': 'Site assigne avec succes',
                'assignment_id': str(assignment.id),
                'session_id': str(session.id) if session else None,
                'assignment': UserSiteAssignmentSerializer(assignment, context={'request': request}).data
            }
            
            return Response(response_data, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors de l\'assignation: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def destroy(self, request, *args, **kwargs):
        """Supprimer une assignation (remplace remove_assignment)"""
        try:
            assignment = self.get_object()
            if not _can_manage_site_assignment(request, assignment.site):
                return Response({
                    'success': False,
                    'message': 'Accès refusé'
                }, status=status.HTTP_403_FORBIDDEN)
            
            # Desactiver l'assignation
            assignment.is_active = False
            assignment.save()
            
            # Desactiver les sessions associees
            UserSiteSession.objects.filter(assignment=assignment).update(is_active=False)
            
            # Creer un log d'audit
            AuditLog.objects.create(
                user=request.user,
                action='REMOVE_SITE',
                target_user=assignment.user,
                site=assignment.site,
                role=assignment.role,
                details={'assignment_id': str(assignment.id)},
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
            
            return Response({
                'success': True,
                'message': 'Assignation supprimee avec succes'
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors de la suppression: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['post'])
    def set_default(self, request, user_id=None, pk=None):
        """Definir un site comme site par defaut"""
        try:
            assignment = self.get_object()
            
            # Definir ce site comme site par defaut
            # La logique de desactivation des autres sites par defaut est geree dans le modele
            assignment.is_default = True
            assignment.save()
            
            # Creer un log d'audit
            AuditLog.objects.create(
                user=request.user,
                action='SET_DEFAULT_SITE',
                target_user=assignment.user,
                site=assignment.site,
                role=assignment.role,
                details={'assignment_id': str(assignment.id)},
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
            
            return Response({
                'success': True,
                'message': 'Site defini comme site par defaut avec succes'
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors de la definition du site par defaut: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['post'])
    def activate(self, request, user_id=None, pk=None):
        """Activer/desactiver une assignation"""
        try:
            assignment = self.get_object()
            is_active = request.data.get('is_active', True)
            
            # Mettre a jour le statut d'activation
            assignment.is_active = is_active
            assignment.save()
            
            # Creer un log d'audit
            AuditLog.objects.create(
                user=request.user,
                action='ACTIVATE_ASSIGNMENT' if is_active else 'DEACTIVATE_ASSIGNMENT',
                target_user=assignment.user,
                site=assignment.site,
                role=assignment.role,
                details={
                    'assignment_id': str(assignment.id),
                    'is_active': is_active
                },
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
            
            return Response({
                'success': True,
                'message': f'Assignation {"activee" if is_active else "desactivee"} avec succes'
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'Erreur lors de la modification du statut: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def get_client_ip(self, request):
        """Recuperer l'adresse IP du client"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

class UserSiteSessionViewSet(viewsets.ReadOnlyModelViewSet):
    """Vue pour la gestion des sessions utilisateur-site (lecture seule)"""
    serializer_class = UserSiteSessionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Recuperer les sessions de l'utilisateur specifie"""
        fake = swagger_fake_queryset(self, UserSiteSession.objects.all())
        if fake is not None:
            return fake
        user_id = self.kwargs.get('user_id')
        if user_id and _can_read_user_scope(self.request, user_id):
            return UserSiteSession.objects.filter(
                user_id=user_id, 
                is_active=True
            ).select_related('site', 'assignment', 'assignment__role')
        return UserSiteSession.objects.none()

class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Vue pour la gestion des logs d'audit (lecture seule)"""
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Recuperer les logs d'audit lies a l'utilisateur (auteur ou cible)."""
        fake = swagger_fake_queryset(self, AuditLog.objects.all())
        if fake is not None:
            return fake
        user_id = self.kwargs.get('user_id')
        if user_id and _can_read_user_scope(self.request, user_id):
            return AuditLog.objects.filter(
                models.Q(user_id=user_id) | models.Q(target_user_id=user_id)
            ).select_related('user', 'target_user', 'site', 'role').order_by('-created_at')
        return AuditLog.objects.none()


class UserSessionViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des sessions utilisateur.
    """
    queryset = UserSession.objects.all()
    serializer_class = UserSessionSerializer
    permission_classes = [permissions.IsAuthenticated] # Changed from IsAdminUser to IsAuthenticated
    
    def get_queryset(self):
        """Filtre les sessions selon les parametres."""
        fake = swagger_fake_queryset(self, UserSession.objects.all())
        if fake is not None:
            return fake
        queryset = UserSession.objects.select_related('user', 'site', 'created_by')
        if not (is_platform_operator(self.request.user) or self.request.user.is_staff):
            queryset = queryset.filter(user=self.request.user)
        
        # Filtres
        user_id = self.request.query_params.get('user_id')
        site_id = self.request.query_params.get('site_id')
        session_type = self.request.query_params.get('session_type')
        is_active = self.request.query_params.get('is_active')
        
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        if site_id:
            queryset = queryset.filter(site_id=site_id)
        if session_type:
            queryset = queryset.filter(session_type=session_type)
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        
        return queryset
    
    def get_serializer_class(self):
        """Retourne le serializer approprie selon l'action."""
        if self.action in ['update', 'partial_update']:
            return UserSessionUpdateSerializer
        return UserSessionSerializer
    
    @action(detail=True, methods=['post'])
    def update_permission(self, request, pk=None):
        """Met a jour une permission specifique de la session."""
        session = self.get_object()
        serializer = SessionPermissionSerializer(data=request.data)
        
        if serializer.is_valid():
            permission_name = serializer.validated_data['permission_name']
            value = serializer.validated_data['value']
            
            # Mettre a jour la permission
            setattr(session, f'can_{permission_name}', value)
            session.save()
            
            # Log de l'action
            try:
                AuditLog.objects.create(
                    user=request.user,
                    action='UPDATE_SESSION_PERMISSION',
                    target_user=session.user,
                    site=session.site,
                    details={
                        'permission': permission_name,
                        'new_value': value,
                        'reason': serializer.validated_data.get('reason', ''),
                        'session_id': session.id
                    }
                )
            except:
                pass
            
            return Response({
                'message': f'Permission {permission_name} mise à jour avec succès',
                'session': UserSessionSerializer(session).data
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def user_summary(self, request):
        """Obtient un resume des sessions d'un utilisateur."""
        user_id = request.query_params.get('user_id')
        if not user_id:
            return Response(
                {'error': 'user_id est requis'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            user = User.objects.get(id=user_id)
            sessions = UserSession.objects.filter(user=user)
            
            summary = {
                'user_id': user.id,
                'total_sessions': sessions.count(),
                'active_sessions': sessions.filter(is_active=True).count(),
                'permanent_sessions': sessions.filter(session_type='permanent').count(),
                'temporary_sessions': sessions.filter(session_type='temporaire').count(),
                'sites_with_admin': sessions.filter(can_admin=True).count(),
                'total_max_sessions': sessions.aggregate(
                    total=models.Sum('max_sessions')
                )['total'] or 0,
                'sessions_by_site': []
            }
            
            # Details par site
            for session in sessions:
                summary['sessions_by_site'].append({
                    'site_id': session.site.id,
                    'site_name': session.site.name,
                    'site_code': session.site.code,
                    'session_type': session.session_type,
                    'is_active': session.is_active,
                    'max_sessions': session.max_sessions,
                    'permissions': {
                        'read': session.can_read,
                        'write': session.can_write,
                        'delete': session.can_delete,
                        'admin': session.can_admin
                    }
                })
            
            return Response(summary)
            
        except User.DoesNotExist:
            return Response(
                {'error': 'Utilisateur non trouve'}, 
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Active ou desactive une session."""
        session = self.get_object()
        is_active = request.data.get('is_active', True)
        
        session.is_active = is_active
        session.save()
        
        # Log de l'action
        try:
            AuditLog.objects.create(
                user=request.user,
                action='ACTIVATE_SESSION' if is_active else 'DEACTIVATE_SESSION',
                target_user=session.user,
                site=session.site,
                details={
                    'session_id': session.id,
                    'new_status': is_active
                }
            )
        except:
            pass
        
        return Response({
            'message': f'Session {"activée" if is_active else "désactivée"} avec succès',
            'session': UserSessionSerializer(session).data
        })


@extend_schema(request=WelcomeEmailSendSerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAdminUser])
def send_welcome_email(request):
    """
    Envoie un email de bienvenue a un utilisateur.
    """
    serializer = WelcomeEmailSendSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        user = User.objects.get(id=serializer.validated_data['user_id'])
        
        # Creer l'enregistrement d'email de bienvenue
        welcome_email = WelcomeEmail.objects.create(
            user=user,
            template_name=serializer.validated_data['template_name'],
            context_data={
                'custom_subject': serializer.validated_data.get('custom_subject'),
                'include_site_info': serializer.validated_data.get('include_site_info', True),
                'include_credentials': serializer.validated_data.get('include_credentials', True),
                'additional_message': serializer.validated_data.get('additional_message', ''),
                'created_by': request.user.username
            },
            created_by=request.user
        )
        
        # Preparer le contexte pour le template
        context = {
            'user': user,
            'sites': [],
            'credentials': {},
            'additional_message': serializer.validated_data.get('additional_message', ''),
            'created_by': request.user.get_full_name() or request.user.username
        }
        
        # Ajouter les informations des sites si demande
        if serializer.validated_data.get('include_site_info', True):
            site_assignments = user.usersiteassignment_set.select_related('site', 'role').all()
            context['sites'] = [
                {
                    'name': assignment.site.name,
                    'code': assignment.site.code,
                    'role': assignment.role.name if assignment.role else 'N/A',
                    'is_default': assignment.is_default
                }
                for assignment in site_assignments
            ]
        
        # Ajouter les informations de connexion si demande
        if serializer.validated_data.get('include_credentials', True):
            context['credentials'] = {
                'username': user.username,
                'email': user.email,
                'login_url': f"{settings.FRONTEND_URL}/login" if hasattr(settings, 'FRONTEND_URL') else '/login'
            }
        
        # Determiner le sujet
        subject = serializer.validated_data.get('custom_subject')
        if not subject:
            if serializer.validated_data['template_name'] == 'welcome_admin':
                subject = 'Bienvenue Administrateur - Pesacore'
            elif serializer.validated_data['template_name'] == 'welcome_supervisor':
                subject = 'Bienvenue Superviseur - Pesacore'
            else:
                subject = 'Bienvenue sur Pesacore'
        
        # Rendre le template (pour l'instant, on utilise un template simple)
        # En production, vous auriez des vrais templates Django
        body = render_welcome_email_template(context, serializer.validated_data['template_name'])
        
        # Envoyer l'email
        try:
            send_mail(
                subject=subject,
                message=body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )
            
            # Marquer comme envoye
            welcome_email.mark_as_sent()
            
            # Log de l'action
            try:
                AuditLog.objects.create(
                    user=request.user,
                    action='SEND_WELCOME_EMAIL',
                    target_user=user,
                    details={
                        'template': serializer.validated_data['template_name'],
                        'email_id': welcome_email.id,
                        'subject': subject
                    }
                )
            except:
                pass
            
            return Response({
                'message': 'Email de bienvenue envoye avec succes',
                'email_id': welcome_email.id,
                'recipient': user.email
            })
            
        except Exception as e:
            welcome_email.mark_as_failed(str(e))
            return Response({
                'error': f'Erreur lors de l\'envoi de l\'email: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except User.DoesNotExist:
        return Response({
            'error': 'Utilisateur non trouve'
        }, status=status.HTTP_404_NOT_FOUND)
    
    except Exception as e:
        return Response({
            'error': f'Erreur inattendue: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


def render_welcome_email_template(context, template_name):
    """
    Rend le template d'email de bienvenue.
    En production, utilisez de vrais templates Django.
    """
    user = context['user']
    sites = context.get('sites', [])
    credentials = context.get('credentials', {})
    additional_message = context.get('additional_message', '')
    created_by = context.get('created_by', '')
    
    body = f"""
Bonjour {user.get_full_name() or user.username},

Bienvenue sur Pesacore !

{additional_message}

Informations de votre compte :
- Nom d'utilisateur : {credentials.get('username', user.username)}
- Email : {credentials.get('email', user.email)}

"""
    
    if sites:
        body += "Sites qui vous sont assignés :\n"
        for site in sites:
            body += f"- {site['name']} ({site['code']}) - Rôle : {site['role']}"
            if site.get('is_default'):
                body += " (Site par défaut)"
            body += "\n"
    
    if credentials.get('login_url'):
        body += f"\nPour vous connecter : {credentials['login_url']}\n"
    
    body += f"""
Si vous avez des questions, n'hesitez pas a contacter l'equipe d'administration.

Cordialement,
L'equipe Pesacore
(Email cree par {created_by})
"""
    
    return body


@extend_schema(responses={200: UserSessionSerializer(many=True)})
@api_view(['GET'])
@permission_classes([IsAdminUser])
def get_user_sessions(request, user_id):
    """
    Obtient toutes les sessions d'un utilisateur.
    """
    try:
        user = User.objects.get(id=user_id)
        sessions = UserSession.objects.filter(user=user).select_related('site', 'created_by')
        
        serializer = UserSessionSerializer(sessions, many=True)
        return Response(serializer.data)
        
    except User.DoesNotExist:
        return Response({
            'error': 'Utilisateur non trouve'
        }, status=status.HTTP_404_NOT_FOUND)


@extend_schema(request=EmptySerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAdminUser])
def bulk_create_sessions(request, user_id):
    """
    Cree des sessions pour tous les sites assignes a un utilisateur.
    """
    try:
        user = User.objects.get(id=user_id)
        
        # Recuperer les assignations de sites
        site_assignments = user.usersiteassignment_set.select_related('site', 'role').all()
        
        if not site_assignments.exists():
            return Response({
                'error': 'Aucun site assigné à cet utilisateur'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        created_sessions = []
        errors = []
        
        with transaction.atomic():
            for assignment in site_assignments:
                # Verifier si une session existe deja
                if UserSession.objects.filter(user=user, site=assignment.site).exists():
                    errors.append(f"Session deja existante pour le site {assignment.site.name}")
                    continue
                
                # Creer la session avec des valeurs par defaut
                session_data = {
                    'user': user,
                    'site': assignment.site,
                    'session_type': 'temporaire',
                    'max_sessions': 3,
                    'session_timeout': 480,  # 8 heures
                    'allowed_hours_start': '08:00',
                    'allowed_hours_end': '18:00',
                    'can_read': True,
                    'can_write': None,  # Utiliser les permissions du role
                    'can_delete': None,  # Utiliser les permissions du role
                    'can_admin': None,   # Utiliser les permissions du role
                    'device_limit': 2,
                    'concurrent_sessions': True,
                    'ip_whitelist': [],
                    'is_active': True,
                    'created_by': request.user
                }
                
                # Ajuster les permissions selon le role
                if assignment.role:
                    if assignment.role.name in ['ADMINISTRATEUR', 'SUPERVISEUR']:
                        session_data['can_write'] = True
                    if assignment.role.name == 'ADMINISTRATEUR':
                        session_data['can_delete'] = True
                        session_data['can_admin'] = True
                
                session = UserSession.objects.create(**session_data)
                created_sessions.append(session)
        
        # Log de l'action
        try:
            AuditLog.objects.create(
                user=request.user,
                action='BULK_CREATE_SESSIONS',
                target_user=user,
                details={
                    'sessions_created': len(created_sessions),
                    'errors': errors
                }
            )
        except:
            pass
        
        return Response({
            'message': f'{len(created_sessions)} sessions creees avec succes',
            'sessions_created': len(created_sessions),
            'errors': errors,
            'sessions': UserSessionSerializer(created_sessions, many=True).data
        })
        
    except User.DoesNotExist:
        return Response({
            'error': 'Utilisateur non trouve'
        }, status=status.HTTP_404_NOT_FOUND)
    
    except Exception as e:
        return Response({
            'error': f'Erreur inattendue: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(request=ResetPasswordSerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAdminUser])
def reset_password(request):
    """Reinitialiser le mot de passe d'un utilisateur et envoyer un email."""
    serializer = ResetPasswordSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        user = User.objects.get(id=serializer.validated_data['user_id'])
        reason = serializer.validated_data.get('reason', 'Réinitialisation administrative')
        send_email = serializer.validated_data.get('send_email', True)
        force_change = serializer.validated_data.get('force_change', True)
        
        # Generer un nouveau mot de passe securise
        import secrets
        import string
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
        new_password = ''.join(secrets.choice(alphabet) for i in range(12))
        
        # Mettre a jour le mot de passe de l'utilisateur
        user.set_password(new_password)
        
        # Forcer le changement de mot de passe si demande
        # Note: Le modele User n'a pas de profil separe, nous utilisons un champ personnalise
        if force_change:
            # Creer ou mettre a jour un enregistrement dans AuditLog pour indiquer le changement force
            AuditLog.objects.create(
                user=request.user,
                action='force_password_change',
                target_user=user,
                details={
                    'reason': reason,
                    'timestamp': timezone.now().isoformat(),
                    'force_change': True
                },
                ip_address=request.META.get('REMOTE_ADDR', ''),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
        
        user.save()
        
        # Envoyer un email avec le nouveau mot de passe si demande
        if send_email and user.email:
            try:
                subject = f'Réinitialisation de mot de passe - {settings.SITE_NAME}'
                
                # Construire le contenu de l'email
                context = {
                    'user_id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'full_name': user.get_full_name() or user.username,
                    'new_password': new_password,
                    'site_name': settings.SITE_NAME,
                    'frontend_url': settings.FRONTEND_URL,
                    'reason': reason,
                    'admin_user_id': request.user.id,
                    'admin_username': request.user.username,
                    'admin_full_name': request.user.get_full_name() or request.user.username,
                    'timestamp': timezone.now().isoformat(),
                }
                
                body = render_reset_password_email_template(context)
                
                send_mail(
                    subject=subject,
                    message=body,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=False,
                )
                
                # Creer un enregistrement d'email
                WelcomeEmail.objects.create(
                    user=user,
                    subject=subject,
                    template_name='reset_password',
                    context_data=context,
                    status='sent',
                    sent_at=timezone.now(),
                    created_by=request.user
                )
                
            except Exception as email_error:
                # Log l'erreur d'email mais ne pas echouer la reinitialisation
                print(f"Erreur lors de l'envoi de l'email: {email_error}")
        
        # Creer un log d'audit
        AuditLog.objects.create(
            user=request.user,
            action='reset_password',
            target_user=user,
            details={
                'reason': reason,
                'email_sent': send_email and user.email,
                'force_change': force_change,
                'timestamp': timezone.now().isoformat()
            },
            ip_address=request.META.get('REMOTE_ADDR', ''),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        return Response({
            'success': True,
            'message': 'Mot de passe reinitialise avec succes',
            'user_id': user.id,
            'username': user.username,
            'email_sent': send_email and user.email,
            'force_change': force_change
        })
        
    except User.DoesNotExist:
        return Response({
            'error': 'Utilisateur non trouve'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'error': f'Erreur lors de la reinitialisation: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


def render_reset_password_email_template(context):
    """Rendre le template d'email pour la reinitialisation de mot de passe."""
    user_full_name = context['full_name']
    new_password = context['new_password']
    site_name = context['site_name']
    frontend_url = context['frontend_url']
    reason = context['reason']
    admin_full_name = context['admin_full_name']
    
    body = f"""
Bonjour {user_full_name},

Votre mot de passe a ete reinitialise par un administrateur ({admin_full_name}).

Raison: {reason}

Nouveau mot de passe: {new_password}

⚠️ IMPORTANT: 
- Ce mot de passe est temporaire
- Vous devrez le changer lors de votre prochaine connexion
- Ne partagez jamais ce mot de passe avec quiconque

Pour vous connecter, rendez-vous sur: {frontend_url}

Si vous n'avez pas demande cette reinitialisation, contactez immediatement l'administration.

Cordialement,
L'equipe {site_name}

---
Cet email a ete envoye automatiquement, merci de ne pas y repondre.
"""
    
    return body.strip()
