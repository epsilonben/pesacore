from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.throttling import AnonRateThrottle
from rest_framework.response import Response
from django.contrib.auth import authenticate, login
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import (
    LoginSerializer, 
    TwoFactorSetupSerializer,
    TwoFactorVerifySerializer,
    EmailVerificationSerializer,
    BackupCodeSerializer
)
from .services import (
    TwoFactorService, 
    EmailVerificationService, 
    LoginSecurityService
)
from .models import TwoFactorAuth, EmailVerificationCode
from django.contrib.auth import get_user_model
from core.utils.responses import success_response, error_response
from drf_spectacular.utils import extend_schema
from core.openapi import (
    ApiEnvelopeSerializer,
    LogoutRequestSerializer,
    RefreshTokenRequestSerializer,
    TotpCodeSerializer,
    EmptySerializer,
)


class LoginRateThrottle(AnonRateThrottle):
    scope = 'login'


@extend_schema(request=LoginSerializer, responses={200: ApiEnvelopeSerializer, 401: ApiEnvelopeSerializer}, auth=[])
@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([LoginRateThrottle])
def login_view(request):
    """Vue de connexion avec support 2FA"""
    User = get_user_model()
    
    serializer = LoginSerializer(data=request.data)
    if not serializer.is_valid():
        return error_response("Donnees invalides", serializer.errors)
    
    username_or_email = serializer.validated_data['username'].strip()
    password = serializer.validated_data['password']
    
    # Authentification de base (accepte username OU email)
    user = authenticate(username=username_or_email, password=password)
    if not user:
        # Tentative via email (souvent saisi dans le formulaire à la place du username)
        try:
            matched = User.objects.get(email__iexact=username_or_email)
            user = authenticate(username=matched.username, password=password)
        except User.DoesNotExist:
            user = None
        except User.MultipleObjectsReturned:
            matched = User.objects.filter(email__iexact=username_or_email).order_by('id').first()
            user = authenticate(username=matched.username, password=password) if matched else None

    if not user:
        return error_response("Identifiants invalides", status_code=status.HTTP_401_UNAUTHORIZED)

    if not user.is_active:
        return error_response("Compte désactivé", status_code=status.HTTP_403_FORBIDDEN)
    
    # IMPORTANT: Recharger l'utilisateur depuis la base pour avoir la dernière version
    user.refresh_from_db()
    
    # Recupere l'IP et User-Agent
    ip_address = request.META.get('REMOTE_ADDR', '')
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    
    # Verifie si la 2FA est requise
    two_factor_required = LoginSecurityService.should_require_2fa(user, ip_address)
    
    if two_factor_required:
        # Enregistre la tentative de connexion
        LoginSecurityService.record_login_attempt(
            user, ip_address, user_agent, 
            success=False, two_factor_required=True
        )
        
        # Genere et envoie le code de verification
        verification_code = EmailVerificationService.create_verification_code(
            user, user.email
        )
        
        if EmailVerificationService.send_verification_email(
            user, verification_code.code, user.email
        ):
            return success_response(
                "Code de verification envoye par email",
                {
                    'two_factor_required': True,
                    'email': user.email,
                    'user_id': user.id
                },
                status_code=status.HTTP_200_OK
            )
        else:
            return error_response("Erreur lors de l'envoi du code de vérification")
    
    # Mettre à jour last_login AVANT de créer le token
    # IMPORTANT: UPDATE_LAST_LOGIN de simplejwt ne fonctionne que lors de la création du RefreshToken
    # mais seulement si le signal est connecté. On fait la mise à jour manuellement pour être sûr.
    from django.utils import timezone
    
    try:
        # Utiliser update() directement sur le queryset pour garantir la mise à jour
        now = timezone.now()
        
        # Mettre à jour directement dans la base de données avec update()
        updated_count = User.objects.filter(id=user.id).update(last_login=now)
        
        if updated_count == 0:
            # Essayer avec get() puis save() en cas d'échec
            try:
                user_db = User.objects.get(id=user.id)
                user_db.last_login = now
                user_db.save(update_fields=['last_login'])
                user = user_db
            except Exception:
                pass
        else:
            # Recharger l'utilisateur depuis la base
            user.refresh_from_db()
            
            # Vérifier que la mise à jour a bien été effectuée
            if user.last_login is None:
                # Réessayer avec save()
                user.last_login = now
                user.save(update_fields=['last_login'])
                user.refresh_from_db()
            
    except Exception:
        # Continuer quand même la connexion même en cas d'erreur
        pass
    
    # Pas de 2FA requise, connexion directe
    # Note: Pas besoin de login() pour les APIs JWT
    refresh = RefreshToken.for_user(user)
    
    # Enregistre la tentative de connexion reussie
    LoginSecurityService.record_login_attempt(
        user, ip_address, user_agent, success=True
    )
    
    return success_response(
        "Connexion réussie",
        {
            'access_token': str(refresh.access_token),
            'refresh_token': str(refresh),
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name
            }
        }
    )


@extend_schema(request=TwoFactorVerifySerializer, responses={200: ApiEnvelopeSerializer}, auth=[])
@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([LoginRateThrottle])
def verify_two_factor(request):
    """Verification du code 2FA"""
    User = get_user_model()
    
    serializer = TwoFactorVerifySerializer(data=request.data)
    if not serializer.is_valid():
        return error_response("Donnees invalides", serializer.errors)
    
    user_id = serializer.validated_data['user_id']
    code = serializer.validated_data['code']
    
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return error_response("Utilisateur non trouve")

    if not user.is_active:
        return error_response("Compte désactivé", status_code=status.HTTP_403_FORBIDDEN)
    
    # Verifie le code
    is_valid, message = EmailVerificationService.verify_code(user, code, user.email)
    
    if not is_valid:
        return error_response(message, status_code=status.HTTP_400_BAD_REQUEST)
    
    # Connexion reussie
    login(request, user)
    refresh = RefreshToken.for_user(user)
    
    # Mettre à jour last_login (login() le fait normalement, mais on s'assure qu'il est à jour)
    from django.utils import timezone
    
    try:
        now = timezone.now()
        updated_count = User.objects.filter(id=user.id).update(last_login=now)
        if updated_count == 0:
            user.last_login = now
            user.save(update_fields=['last_login'])
        else:
            user.refresh_from_db()
    except Exception:
        pass
    
    # Enregistre la tentative de connexion reussie avec 2FA
    ip_address = request.META.get('REMOTE_ADDR', '')
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    LoginSecurityService.record_login_attempt(
        user, ip_address, user_agent, 
        success=True, two_factor_required=True, two_factor_success=True
    )
    
    return success_response(
        "Authentification a deux facteurs reussie",
        {
            'access_token': str(refresh.access_token),
            'refresh_token': str(refresh),
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name
            }
        }
    )


@extend_schema(request=EmailVerificationSerializer, responses={200: ApiEnvelopeSerializer}, auth=[])
@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([LoginRateThrottle])
def resend_verification_code(request):
    """Renvoie un nouveau code de verification"""
    User = get_user_model()
    
    serializer = EmailVerificationSerializer(data=request.data)
    if not serializer.is_valid():
        return error_response("Donnees invalides", serializer.errors)
    
    user_id = serializer.validated_data['user_id']
    
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return error_response("Utilisateur non trouve")
    
    # Verifie le delai entre les envois (limite a 1 minute)
    last_code = EmailVerificationCode.objects.filter(
        user=user, 
        email=user.email,
        created_at__gte=timezone.now() - timezone.timedelta(minutes=1)
    ).first()
    
    if last_code:
        return error_response("Veuillez attendre avant de demander un nouveau code")
    
    # Renvoie le code
    success, message = EmailVerificationService.resend_verification_code(user, user.email)
    
    if success:
        return success_response(message)
    else:
        return error_response(message)


@extend_schema(request=TwoFactorSetupSerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def setup_two_factor(request):
    """Configuration de l'authentification a deux facteurs"""
    serializer = TwoFactorSetupSerializer(data=request.data)
    if not serializer.is_valid():
        return error_response("Données invalides", serializer.errors)
    
    user = request.user
    two_factor_type = serializer.validated_data['type']
    
    if two_factor_type == 'email':
        # Active la 2FA par email
        two_factor, created = TwoFactorAuth.objects.get_or_create(user=user)
        two_factor.is_enabled = True
        two_factor.save()
        
        # Envoie un code de verification pour confirmer
        verification_code = EmailVerificationService.create_verification_code(
            user, user.email
        )
        
        if EmailVerificationService.send_verification_email(
            user, verification_code.code, user.email
        ):
            return success_response(
                "Authentification a deux facteurs activee par email. Verifiez votre email pour confirmer.",
                {'verification_required': True}
            )
        else:
            return error_response("Erreur lors de l'envoi du code de vérification")
    
    elif two_factor_type == 'totp':
        # Active la 2FA par TOTP (Google Authenticator, etc.)
        secret = TwoFactorService.generate_totp_secret()
        totp_uri = TwoFactorService.generate_totp_uri(secret, user.username)
        
        two_factor, created = TwoFactorAuth.objects.get_or_create(user=user)
        two_factor.secret_key = secret
        two_factor.is_enabled = True
        two_factor.save()
        
        return success_response(
            "Authentification a deux facteurs TOTP configuree",
            {
                'secret': secret,
                'totp_uri': totp_uri,
                'backup_codes': two_factor.backup_codes
            }
        )
    
    return error_response("Type d'authentification non supporté")


@extend_schema(request=TotpCodeSerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_totp_code(request):
    """Verification d'un code TOTP"""
    code = request.data.get('code')
    if not code:
        return error_response("Code requis")
    
    user = request.user
    try:
        two_factor = user.two_factor_auth
        if not two_factor.is_enabled:
            return error_response("Authentification a deux facteurs non activee")
        
        if TwoFactorService.verify_totp_code(two_factor.secret_key, code):
            return success_response("Code TOTP verifie avec succes")
        else:
            return error_response("Code TOTP invalide")
            
    except TwoFactorAuth.DoesNotExist:
        return error_response("Authentification a deux facteurs non configuree")


@extend_schema(request=BackupCodeSerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_backup_code(request):
    """Verification d'un code de sauvegarde"""
    serializer = BackupCodeSerializer(data=request.data)
    if not serializer.is_valid():
        return error_response("Données invalides", serializer.errors)
    
    user = request.user
    backup_code = serializer.validated_data['backup_code']
    
    try:
        two_factor = user.two_factor_auth
        if not two_factor.is_enabled:
            return error_response("Authentification a deux facteurs non activee")
        
        if backup_code in two_factor.backup_codes:
            # Supprime le code utilise
            two_factor.backup_codes.remove(backup_code)
            two_factor.save()
            
            return success_response("Code de sauvegarde verifie avec succes")
        else:
            return error_response("Code de sauvegarde invalide")
            
    except TwoFactorAuth.DoesNotExist:
        return error_response("Authentification a deux facteurs non configuree")


@extend_schema(request=EmptySerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def disable_two_factor(request):
    """Desactive l'authentification a deux facteurs"""
    user = request.user
    
    try:
        two_factor = user.two_factor_auth
        two_factor.is_enabled = False
        two_factor.save()
        
        return success_response("Authentification à deux facteurs désactivée")
        
    except TwoFactorAuth.DoesNotExist:
        return error_response("Authentification à deux facteurs non configurée")


@extend_schema(responses={200: ApiEnvelopeSerializer})
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def two_factor_status(request):
    """Recupere le statut de l'authentification a deux facteurs"""
    user = request.user
    
    try:
        two_factor = user.two_factor_auth
        return success_response(
            "Statut récupéré",
            {
                'is_enabled': two_factor.is_enabled,
                'has_backup_codes': len(two_factor.backup_codes) > 0,
                'backup_codes_count': len(two_factor.backup_codes)
            }
        )
        
    except TwoFactorAuth.DoesNotExist:
        return success_response(
            "Statut recupere",
            {
                'is_enabled': False,
                'has_backup_codes': False,
                'backup_codes_count': 0
            }
        )


@extend_schema(responses={200: ApiEnvelopeSerializer})
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile(request):
    """Recupere le profil de l'utilisateur connecte avec ses sites et ponts bascule"""
    user = request.user
    import logging
    logger = logging.getLogger(__name__)
    try:
        # Two factor status
        try:
            two_factor = user.two_factor_auth
            two_factor_status = {
                'is_enabled': two_factor.is_enabled,
                'has_backup_codes': len(two_factor.backup_codes) > 0,
                'backup_codes_count': len(two_factor.backup_codes)
            }
        except TwoFactorAuth.DoesNotExist:
            two_factor_status = {
                'is_enabled': False,
                'has_backup_codes': False,
                'backup_codes_count': 0
            }
        
        # Déterminer le rôle
        if user.is_superuser:
            user_role = {
                'name': 'PLATFORM_SUPER_ADMIN',
                'display_name': 'Super Administrateur de Plateforme',
                'level': 0,
                'type': 'PLATFORM'
            }
        elif user.is_staff:
            user_role = {
                'name': 'PLATFORM_ADMIN',
                'display_name': 'Administrateur de Plateforme',
                'level': 1,
                'type': 'PLATFORM'
            }
        else:
            user_role = {
                'name': 'USER',
                'display_name': 'Utilisateur',
                'level': 15,
                'type': 'OPERATIONAL'
            }
        
        # Récupérer les sites et tenants de l'utilisateur
        from sitesmgmt.models import Site, Tenant
        from sitesmgmt.models import UserSiteAssignment
        
        # Récupérer les affectations de sites de l'utilisateur
        user_sites = UserSiteAssignment.objects.filter(
            user=user,
            is_active=True
        ).select_related('site', 'site__tenant')
        
        sites_data = []
        for user_site in user_sites:
            site = user_site.site
            site_data = {
                'id': str(site.id),
                'name': site.name,
                'code': site.code,
                'address': site.address,
                'tenant': {
                    'id': str(site.tenant.id),
                    'name': site.tenant.name,
                    'code': site.tenant.code
                },
                'role_on_site': user_site.role.name if user_site.role else None,
                'is_default': user_site.is_default,
                'assigned_at': user_site.created_at
            }
            sites_data.append(site_data)
        
        # Déterminer le site par défaut
        default_site = None
        default_user_site = user_sites.filter(is_default=True).first()
        if default_user_site:
            default_site = {
                'id': str(default_user_site.site.id),
                'name': default_user_site.site.name,
                'code': default_user_site.site.code
            }
        
        # Permissions selon le rôle
        role_name = user_role['name']
        show_tenant_field = False
        show_site_field = False
        default_tenant = None
        available_sites = []
        all_tenants = []  # Initialiser pour tous les cas
        
        if role_name in ['PLATFORM_SUPER_ADMIN', 'PLATFORM_SUPPORT', 'PLATFORM_ADMIN']:
            # Rôles plateforme : peuvent sélectionner n'importe quel tenant
            show_tenant_field = True
            show_site_field = True
            # Pour les rôles plateforme, récupérer tous les tenants
            all_tenants = Tenant.objects.filter(is_active=True).values('id', 'name', 'code')
            
        elif role_name in ['TENANT_ADMIN', 'TENANT_MANAGER', 'TENANT_OWNER']:
            # Rôles tenant : tenant fixe, sites du tenant
            show_tenant_field = False
            show_site_field = True
            if sites_data:
                default_tenant = sites_data[0]['tenant']
                # Filtrer les sites du tenant
                available_sites = [site for site in sites_data if site['tenant']['id'] == default_tenant['id']]
            
        elif role_name in ['SITE_ADMIN', 'SITE_MANAGER', 'SITE_SUPERVISOR']:
            # Rôles site : tenant fixe, sites assignés uniquement
            show_tenant_field = False
            show_site_field = True
            if sites_data:
                default_tenant = sites_data[0]['tenant']
                # Seulement les sites assignés à l'utilisateur
                available_sites = sites_data
            
        elif role_name in ['ADMIN', 'MANAGER']:
            # Rôles opérationnels : tenant et site fixes
            show_tenant_field = False
            show_site_field = False
            if sites_data:
                default_tenant = sites_data[0]['tenant']
                available_sites = sites_data[:1]  # Seulement le premier site
        
        profile_data = {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name or '',
            'last_name': user.last_name or '',
            'full_name': user.get_full_name(),
            'phone': getattr(user, 'phone', ''),
            'two_factor_status': two_factor_status,
            'role': user_role,
            'default_site': default_site,
            'sites': sites_data,
            'sites_count': len(sites_data),
            'has_sites': len(sites_data) > 0,
            'permissions': {
                'show_tenant_field': show_tenant_field,
                'show_site_field': show_site_field,
                'default_tenant': default_tenant,
                'available_sites': available_sites,
                'all_tenants': list(all_tenants) if role_name in ['PLATFORM_SUPER_ADMIN', 'PLATFORM_SUPPORT', 'PLATFORM_ADMIN'] else []
            }
        }
        
        return success_response(
            "Profil utilisateur recupere avec succes",
            profile_data
        )
    
    except Exception as e:
        logger.error(f"❌ ERREUR dans user_profile: {str(e)}")
        import traceback
        logger.error(f"❌ Traceback: {traceback.format_exc()}")
        
        return error_response(f"Erreur: {str(e)}", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(request=LogoutRequestSerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """Vue de déconnexion qui blacklist le refresh token"""
    try:
        refresh_token = request.data.get('refresh_token')
        if refresh_token:
            # Blacklist le refresh token
            token = RefreshToken(refresh_token)
            token.blacklist()
            return success_response("Déconnexion réussie")
        else:
            return error_response("Token de rafraîchissement requis", status_code=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return error_response(f"Erreur lors de la déconnexion: {str(e)}", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(request=RefreshTokenRequestSerializer, responses={200: ApiEnvelopeSerializer}, auth=[])
@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([LoginRateThrottle])
def refresh_token_view(request):
    """Vue de rafraîchissement du token d'accès"""
    try:
        refresh_token = request.data.get('refresh')
        if not refresh_token:
            return error_response("Token de rafraîchissement requis", status_code=status.HTTP_400_BAD_REQUEST)
        
        token = RefreshToken(refresh_token)
        user_id = token.get('user_id')
        User = get_user_model()
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return error_response("Utilisateur introuvable", status_code=status.HTTP_401_UNAUTHORIZED)
        if not user.is_active:
            try:
                token.blacklist()
            except Exception:
                pass
            return error_response("Compte désactivé", status_code=status.HTTP_403_FORBIDDEN)

        from rest_framework_simplejwt.settings import api_settings as jwt_settings

        new_access_token = token.access_token
        refresh_out = str(token)
        if jwt_settings.ROTATE_REFRESH_TOKENS:
            if jwt_settings.BLACKLIST_AFTER_ROTATION:
                try:
                    token.blacklist()
                except Exception:
                    pass
            token.set_jti()
            token.set_exp()
            token.set_iat()
            refresh_out = str(token)

        return success_response(
            "Token rafraîchi avec succès",
            {
                'access': str(new_access_token),
                'refresh': refresh_out
            }
        )
        
    except Exception as e:
        return error_response(f"Erreur lors du rafraîchissement du token: {str(e)}", status_code=status.HTTP_400_BAD_REQUEST)
