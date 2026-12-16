"""
Vues simples pour la création d'utilisateurs sans système de permissions complexe.
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from platformmgmt.permissions import IsPlatformAdmin
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import logging

from .simple_user_serializer import SimpleUserCreateSerializer, SmartUserSerializer, UserUpdateSerializer, ChangePasswordSerializer
from drf_spectacular.utils import extend_schema
from core.openapi import ApiEnvelopeSerializer, EmptySerializer

User = get_user_model()
logger = logging.getLogger(__name__)


def send_welcome_email(user, temp_password=None, tenant=None, role=None):
    """
    Envoie un email de bienvenue à un nouvel utilisateur.
    """
    try:
        # Préparer le contexte pour le template
        context = {
            'user': user,
            'temp_password': temp_password or 'Non généré',
            'platform_name': getattr(settings, 'SITE_NAME', 'Pesacore'),
            'login_url': getattr(settings, 'FRONTEND_URL', 'https://app.pontbascule.ci') + '/login',
            'support_email': getattr(settings, 'ADMIN_EMAIL', 'admin@pesacore.app'),
            'tenant': tenant,
            'role': role,
            'role_display': {
                'TENANT_ADMIN': 'Administrateur',
                'TENANT_MANAGER': 'Gestionnaire',
                'TENANT_OWNER': 'Propriétaire'
            }.get(role, role) if role else None
        }
        
        # Rendre les templates HTML et texte
        html_message = render_to_string('platform/emails/user_welcome.html', context)
        plain_message = render_to_string('platform/emails/user_welcome.txt', context)
        
        # Envoyer l'email
        send_mail(
            subject=f'Bienvenue sur {context["platform_name"]}',
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False,
        )
        
        logger.info(f"Email de bienvenue envoyé à {user.email}")
        return True
        
    except Exception as e:
        logger.error(f"Erreur lors de l'envoi de l'email de bienvenue: {e}")
        return False


@extend_schema(request=SimpleUserCreateSerializer, responses={201: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPlatformAdmin])
def create_simple_user(request):
    """
    Crée un nouvel utilisateur avec un mot de passe temporaire.
    
    POST /api/v1/platform/create-user/
    {
        "username": "nouvel_utilisateur",
        "email": "user@example.com",
        "first_name": "Prénom",
        "last_name": "Nom",
        "is_active": true
    }
    """
    try:
        serializer = SimpleUserCreateSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            
            # Préparer la réponse
            response_data = {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'is_active': user.is_active,
                'temp_password': getattr(user, 'temp_password', None),
                'message': 'Utilisateur créé avec succès'
            }
            
            # Envoyer un email de bienvenue si configuré
            try:
                if hasattr(settings, 'EMAIL_HOST') and settings.EMAIL_HOST:
                    send_mail(
                        'Bienvenue sur la plateforme Pesacore',
                        f'Votre compte a été créé.\n\nNom d\'utilisateur: {user.username}\nMot de passe temporaire: {getattr(user, "temp_password", "Non généré")}\n\nVeuillez changer votre mot de passe lors de votre première connexion.',
                        settings.DEFAULT_FROM_EMAIL,
                        [user.email],
                        fail_silently=True,
                    )
                    response_data['email_sent'] = True
                else:
                    response_data['email_sent'] = False
                    logger.info(f"Email non envoyé - configuration email non disponible")
            except Exception as e:
                logger.error(f"Erreur lors de l'envoi de l'email: {e}")
                response_data['email_sent'] = False
            
            return Response(response_data, status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            
    except Exception as e:
        logger.error(f"Erreur lors de la création de l'utilisateur: {e}")
        return Response(
            {'error': f'Erreur lors de la création: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@extend_schema(request=SmartUserSerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPlatformAdmin])
def smart_user_handler(request):
    """
    Gère intelligemment la création ou la sélection d'utilisateurs.
    
    POST /api/v1/platform/smart-user/
    
    Pour créer un utilisateur:
    {
        "mode": "create",
        "username": "nouvel_utilisateur",
        "email": "user@example.com",
        "first_name": "Prénom",
        "last_name": "Nom"
    }
    
    Pour sélectionner un utilisateur existant:
    {
        "mode": "select",
        "user_id": 123
    }
    """
    try:
        serializer = SmartUserSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            
            # Préparer la réponse
            response_data = {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'is_active': user.is_active,
                'created_new': getattr(user, 'created_new', False),
                'temp_password': getattr(user, 'temp_password', None),
                'message': 'Utilisateur créé avec succès' if getattr(user, 'created_new', False) else 'Utilisateur sélectionné avec succès'
            }
            
            # Envoyer un email de bienvenue seulement si c'est un nouvel utilisateur
            if getattr(user, 'created_new', False):
                email_sent = send_welcome_email(
                    user=user,
                    temp_password=getattr(user, 'temp_password', None)
                )
                response_data['email_sent'] = email_sent
            else:
                response_data['email_sent'] = False
            
            return Response(response_data, status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            
    except Exception as e:
        logger.error(f"Erreur lors du traitement de l'utilisateur: {e}")
        return Response(
            {'error': f'Erreur lors du traitement: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@extend_schema(request=UserUpdateSerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated, IsPlatformAdmin])
def update_user(request, user_id):
    """
    Modifie les informations d'un utilisateur existant.
    
    PUT/PATCH /api/v1/platform/users/{user_id}/
    {
        "username": "nouveau_username",
        "email": "nouveau@example.com",
        "first_name": "Nouveau Prénom",
        "last_name": "Nouveau Nom",
        "is_active": true
    }
    """
    try:
        # Récupérer l'utilisateur
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response(
                {'error': 'Utilisateur non trouvé'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Sérialiser et valider les données
        serializer = UserUpdateSerializer(user, data=request.data, partial=request.method == 'PATCH')
        if serializer.is_valid():
            updated_user = serializer.save()
            
            # Préparer la réponse
            response_data = {
                'id': updated_user.id,
                'username': updated_user.username,
                'email': updated_user.email,
                'first_name': updated_user.first_name,
                'last_name': updated_user.last_name,
                'is_active': updated_user.is_active,
                'message': 'Utilisateur modifié avec succès'
            }
            
            return Response(response_data, status=status.HTTP_200_OK)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            
    except Exception as e:
        logger.error(f"Erreur lors de la modification de l'utilisateur: {e}")
        return Response(
            {'error': f'Erreur lors de la modification: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@extend_schema(request=ChangePasswordSerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPlatformAdmin])
def change_user_password(request, user_id):
    """
    Change le mot de passe d'un utilisateur.
    
    POST /api/v1/platform/users/{user_id}/change-password/
    {
        "new_password": "nouveau_mot_de_passe",
        "confirm_password": "nouveau_mot_de_passe"
    }
    """
    try:
        # Récupérer l'utilisateur
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response(
                {'error': 'Utilisateur non trouvé'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Sérialiser et valider les données
        serializer = ChangePasswordSerializer(data=request.data)
        if serializer.is_valid():
            # Changer le mot de passe
            serializer.save(user)
            
            # Préparer la réponse
            response_data = {
                'message': 'Mot de passe modifié avec succès',
                'user_id': user.id,
                'username': user.username
            }
            
            # Envoyer un email de notification si configuré
            try:
                if hasattr(settings, 'EMAIL_HOST') and settings.EMAIL_HOST:
                    send_mail(
                        'Changement de mot de passe - Plateforme Pont Bascule',
                        f'Votre mot de passe a été modifié avec succès.\n\nNom d\'utilisateur: {user.username}\n\nSi vous n\'avez pas effectué cette modification, veuillez contacter l\'administrateur.',
                        settings.DEFAULT_FROM_EMAIL,
                        [user.email],
                        fail_silently=True,
                    )
                    response_data['email_sent'] = True
                else:
                    response_data['email_sent'] = False
                    logger.info(f"Email non envoyé - configuration email non disponible")
            except Exception as e:
                logger.error(f"Erreur lors de l'envoi de l'email: {e}")
                response_data['email_sent'] = False
            
            return Response(response_data, status=status.HTTP_200_OK)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            
    except Exception as e:
        logger.error(f"Erreur lors du changement de mot de passe: {e}")
        return Response(
            {'error': f'Erreur lors du changement de mot de passe: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@extend_schema(request=EmptySerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPlatformAdmin])
def test_email_sending(request):
    """
    Test d'envoi d'email simple pour vérifier la configuration.
    
    POST /api/v1/platform/test-email/
    {
        "email": "test@example.com",
        "subject": "Test d'envoi d'email",
        "message": "Message de test"
    }
    """
    try:
        email = request.data.get('email', 'benoitngoran@gmail.com')
        subject = request.data.get('subject', 'Test d\'envoi d\'email - Plateforme Pont Bascule')
        message = request.data.get('message', 'Ceci est un test d\'envoi d\'email depuis la plateforme Pesacore.')
        
        # Vérifier la configuration email
        if not hasattr(settings, 'EMAIL_HOST') or not settings.EMAIL_HOST:
            return Response(
                {'error': 'Configuration email non trouvée dans les paramètres'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Envoyer l'email de test
        try:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )
            
            logger.info(f"Email de test envoyé avec succès à {email}")
            
            return Response({
                'message': f'Email de test envoyé avec succès à {email}',
                'email_sent': True,
                'recipient': email,
                'subject': subject
            }, status=status.HTTP_200_OK)
            
        except Exception as email_error:
            logger.error(f"Erreur lors de l'envoi de l'email: {email_error}")
            return Response(
                {'error': f'Erreur lors de l\'envoi de l\'email: {str(email_error)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            
    except Exception as e:
        logger.error(f"Erreur lors du test d'envoi d'email: {e}")
        return Response(
            {'error': f'Erreur lors du test d\'envoi d\'email: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
