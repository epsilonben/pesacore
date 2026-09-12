"""
Services pour la gestion de la plateforme multi-tenant.
"""
import secrets
import string
from accounts.models import User
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.db import transaction

from sitesmgmt.models import Tenant, Site
from sitesmgmt.models import UserSiteAssignment
from accounts.models import Role
from .models import PlatformRole, TenantCreationLog, TenantInvitation, PlatformAuditLog
from .permissions import assign_platform_role


def generate_temp_password(length=12):
    """
    Générer un mot de passe temporaire sécurisé.
    """
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    password = ''.join(secrets.choice(alphabet) for _ in range(length))
    return password


def get_client_ip(request):
    """
    Récupérer l'adresse IP du client depuis la requête.
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def log_platform_action(user, action, resource_type, resource_id=None, resource_name=None, details=None, request=None):
    """
    Logger une action de la plateforme.
    """
    PlatformAuditLog.objects.create(
        user=user,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        resource_name=resource_name,
        details=details or {},
        ip_address=get_client_ip(request) if request else None,
        user_agent=request.META.get('HTTP_USER_AGENT', '') if request else ''
    )


def send_tenant_admin_credentials(user, tenant, site, temp_password, request=None):
    """
    Envoyer les credentials par email à l'administrateur du tenant.
    """
    try:
        # Préparer les données pour l'email
        context = {
            'user': user,
            'tenant': tenant,
            'site': site,
            'temp_password': temp_password,
            'login_url': f"{settings.FRONTEND_URL}/login",
            'platform_name': getattr(settings, 'PLATFORM_NAME', 'Pesacore'),
            'support_email': getattr(settings, 'SUPPORT_EMAIL', 'support@pontbascule.com'),
        }
        
        # Rendu du template HTML
        html_content = render_to_string('platform/emails/tenant_admin_welcome.html', context)
        text_content = render_to_string('platform/emails/tenant_admin_welcome.txt', context)
        
        # Envoi de l'email
        send_mail(
            subject=f'Bienvenue sur {tenant.name} - Credentials de connexion',
            message=text_content,
            html_message=html_content,
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@pontbascule.com'),
            recipient_list=[user.email],
            fail_silently=False,
        )
        
        # Logger l'envoi
        log_platform_action(
            user=request.user if request else None,
            action='CREDENTIALS_SENT',
            resource_type='user',
            resource_id=user.id,
            resource_name=user.username,
            details={
                'tenant_id': tenant.id,
                'tenant_name': tenant.name,
                'email': user.email,
                'site_id': site.id,
                'site_name': site.name
            },
            request=request
        )
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de l'envoi de l'email: {e}")
        return False


def send_tenant_invitation(invitation, request=None):
    """
    Envoyer une invitation par email.
    """
    try:
        # Préparer les données pour l'email
        context = {
            'invitation': invitation,
            'tenant': invitation.tenant,
            'site': invitation.site,
            'role': invitation.role,
            'invited_by': invitation.invited_by,
            'accept_url': f"{settings.FRONTEND_URL}/invitation/accept/{invitation.token}",
            'platform_name': getattr(settings, 'PLATFORM_NAME', 'Pesacore'),
            'support_email': getattr(settings, 'SUPPORT_EMAIL', 'support@pontbascule.com'),
        }
        
        # Rendu du template HTML
        html_content = render_to_string('platform/emails/tenant_invitation.html', context)
        text_content = render_to_string('platform/emails/tenant_invitation.txt', context)
        
        # Envoi de l'email
        send_mail(
            subject=f'Invitation à rejoindre {invitation.tenant.name}',
            message=text_content,
            html_message=html_content,
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@pontbascule.com'),
            recipient_list=[invitation.email],
            fail_silently=False,
        )
        
        # Logger l'envoi
        log_platform_action(
            user=invitation.invited_by,
            action='INVITATION_SENT',
            resource_type='invitation',
            resource_id=invitation.id,
            resource_name=invitation.email,
            details={
                'tenant_id': invitation.tenant.id,
                'tenant_name': invitation.tenant.name,
                'email': invitation.email,
                'role': invitation.role.name,
                'site_id': invitation.site.id if invitation.site else None,
                'site_name': invitation.site.name if invitation.site else None
            },
            request=request
        )
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de l'envoi de l'invitation: {e}")
        return False


@transaction.atomic
def create_tenant_with_admin(tenant_data, admin_data, default_site_data, created_by, request=None):
    """
    Créer un tenant avec son premier administrateur.
    """
    try:
        # 1. Créer le tenant
        tenant = Tenant.objects.create(
            name=tenant_data['name'],
            code=tenant_data['code'],
            is_active=True,
            created_at=timezone.now(),
            updated_at=timezone.now()
        )
        
        # Logger la création du tenant
        TenantCreationLog.objects.create(
            tenant=tenant,
            admin_user=None,  # Pas encore créé
            created_by=created_by,
            action='TENANT_CREATED',
            details={
                'tenant_name': tenant.name,
                'tenant_code': tenant.code,
                'created_by': created_by.username
            },
            ip_address=get_client_ip(request) if request else None,
            user_agent=request.META.get('HTTP_USER_AGENT', '') if request else ''
        )
        
        # 2. Créer le premier site par défaut
        default_site = Site.objects.create(
            tenant=tenant,
            name=default_site_data['name'],
            code=default_site_data['code'],
            site_type=default_site_data.get('site_type', 'STANDARD'),
            address=default_site_data.get('address', ''),
            is_active=True,
            created_at=timezone.now(),
            updated_at=timezone.now()
        )
        
        # Logger la création du site
        TenantCreationLog.objects.create(
            tenant=tenant,
            admin_user=None,  # Pas encore créé
            created_by=created_by,
            action='DEFAULT_SITE_CREATED',
            details={
                'site_name': default_site.name,
                'site_code': default_site.code,
                'site_type': default_site.site_type
            },
            ip_address=get_client_ip(request) if request else None,
            user_agent=request.META.get('HTTP_USER_AGENT', '') if request else ''
        )
        
        # 3. Créer l'utilisateur administrateur
        admin_user = User.objects.create_user(
            username=admin_data['username'],
            email=admin_data['email'],
            first_name=admin_data['first_name'],
            last_name=admin_data['last_name'],
            is_active=True
        )
        
        # Générer un mot de passe temporaire
        temp_password = generate_temp_password()
        admin_user.set_password(temp_password)
        admin_user.save()
        
        # Logger la création de l'utilisateur
        TenantCreationLog.objects.create(
            tenant=tenant,
            admin_user=admin_user,
            created_by=created_by,
            action='ADMIN_ASSIGNED',
            details={
                'admin_username': admin_user.username,
                'admin_email': admin_user.email,
                'admin_name': f"{admin_user.first_name} {admin_user.last_name}"
            },
            ip_address=get_client_ip(request) if request else None,
            user_agent=request.META.get('HTTP_USER_AGENT', '') if request else ''
        )
        
        # 4. Assigner le rôle TENANT_OWNER
        tenant_owner_role = PlatformRole.objects.get(name='TENANT_OWNER')
        assign_platform_role(admin_user, 'TENANT_OWNER', created_by)
        
        # 5. Assigner au site par défaut
        from accounts.models import Role as AccountsRole
        operational_role = AccountsRole.objects.get(name='ADMINISTRATEUR')
        UserSiteAssignment.objects.create(
            user=admin_user,
            site=default_site,
            role=operational_role,
            session_type='PERMANENTE',
            is_active=True,
            is_default=True,
            created_by=created_by
        )
        
        # 6. Envoyer les credentials par email
        email_sent = send_tenant_admin_credentials(admin_user, tenant, default_site, temp_password, request)
        
        # Logger l'envoi des credentials
        TenantCreationLog.objects.create(
            tenant=tenant,
            admin_user=admin_user,
            created_by=created_by,
            action='CREDENTIALS_SENT',
            details={
                'email_sent': email_sent,
                'email_address': admin_user.email
            },
            ip_address=get_client_ip(request) if request else None,
            user_agent=request.META.get('HTTP_USER_AGENT', '') if request else ''
        )
        
        # Logger l'action globale
        log_platform_action(
            user=created_by,
            action='TENANT_CREATED',
            resource_type='tenant',
            resource_id=tenant.id,
            resource_name=tenant.name,
            details={
                'tenant_name': tenant.name,
                'tenant_code': tenant.code,
                'admin_username': admin_user.username,
                'admin_email': admin_user.email,
                'default_site_name': default_site.name,
                'default_site_code': default_site.code,
                'email_sent': email_sent
            },
            request=request
        )
        
        return {
            'success': True,
            'tenant': tenant,
            'admin_user': admin_user,
            'default_site': default_site,
            'temp_password': temp_password,
            'email_sent': email_sent
        }
        
    except Exception as e:
        print(f"❌ Erreur lors de la création du tenant: {e}")
        return {
            'success': False,
            'error': str(e)
        }


def create_tenant_invitation(tenant, email, role_name, site=None, invited_by=None, request=None):
    """
    Créer une invitation pour rejoindre un tenant.
    """
    try:
        # Vérifier si une invitation existe déjà
        existing_invitation = TenantInvitation.objects.filter(
            tenant=tenant,
            email=email,
            status='PENDING'
        ).first()
        
        if existing_invitation:
            return {
                'success': False,
                'error': 'Une invitation est déjà en cours pour cet email'
            }
        
        # Récupérer le rôle
        platform_role = PlatformRole.objects.get(name=role_name, is_active=True)
        
        # Créer l'invitation
        invitation = TenantInvitation.objects.create(
            tenant=tenant,
            email=email,
            role=platform_role,
            site=site,
            invited_by=invited_by,
            expires_at=timezone.now() + timezone.timedelta(days=7)  # Expire dans 7 jours
        )
        
        # Envoyer l'email d'invitation
        email_sent = send_tenant_invitation(invitation, request)
        
        return {
            'success': True,
            'invitation': invitation,
            'email_sent': email_sent
        }
        
    except Exception as e:
        print(f"❌ Erreur lors de la création de l'invitation: {e}")
        return {
            'success': False,
            'error': str(e)
        }


def accept_tenant_invitation(invitation_token, user, request=None):
    """
    Accepter une invitation de tenant.
    """
    try:
        invitation = TenantInvitation.objects.get(
            token=invitation_token,
            status='PENDING'
        )
        
        # Vérifier si l'invitation n'a pas expiré
        if invitation.is_expired():
            invitation.status = 'EXPIRED'
            invitation.save()
            return {
                'success': False,
                'error': 'L\'invitation a expiré'
            }
        
        # Assigner le rôle à l'utilisateur
        assign_platform_role(user, invitation.role.name, invitation.invited_by)
        
        # Assigner au site si spécifié
        if invitation.site:
            django_role = Role.objects.get(name=invitation.role.name)
            UserSiteAssignment.objects.create(
                user=user,
                site=invitation.site,
                role=django_role,
                session_type='PERMANENTE',
                is_active=True,
                is_default=False,
                created_by=invitation.invited_by
            )
        
        # Marquer l'invitation comme acceptée
        invitation.status = 'ACCEPTED'
        invitation.accepted_at = timezone.now()
        invitation.accepted_by = user
        invitation.save()
        
        # Logger l'acceptation
        log_platform_action(
            user=user,
            action='INVITATION_ACCEPTED',
            resource_type='invitation',
            resource_id=invitation.id,
            resource_name=invitation.email,
            details={
                'tenant_id': invitation.tenant.id,
                'tenant_name': invitation.tenant.name,
                'role': invitation.role.name,
                'site_id': invitation.site.id if invitation.site else None,
                'site_name': invitation.site.name if invitation.site else None
            },
            request=request
        )
        
        return {
            'success': True,
            'invitation': invitation,
            'tenant': invitation.tenant,
            'role': invitation.role,
            'site': invitation.site
        }
        
    except TenantInvitation.DoesNotExist:
        return {
            'success': False,
            'error': 'Invitation non trouvée ou déjà traitée'
        }
    except Exception as e:
        print(f"❌ Erreur lors de l'acceptation de l'invitation: {e}")
        return {
            'success': False,
            'error': str(e)
        }


def get_tenant_statistics(tenant):
    """
    Récupérer les statistiques d'un tenant.
    """
    try:
        sites = Site.objects.filter(tenant=tenant, is_active=True)
        users = UserSiteAssignment.objects.filter(
            site__tenant=tenant,
            is_active=True
        ).values_list('user', flat=True).distinct()
        
        return {
            'tenant_id': tenant.id,
            'tenant_name': tenant.name,
            'tenant_code': tenant.code,
            'is_active': tenant.is_active,
            'sites_count': sites.count(),
            'users_count': len(users),
            'created_at': tenant.created_at,
            'last_updated': tenant.updated_at
        }
        
    except Exception as e:
        print(f"❌ Erreur lors de la récupération des statistiques: {e}")
        return None


def get_platform_statistics():
    """
    Récupérer les statistiques globales de la plateforme.
    """
    try:
        tenants = Tenant.objects.all()
        active_tenants = tenants.filter(is_active=True)
        sites = Site.objects.filter(is_active=True)
        users = UserSiteAssignment.objects.filter(is_active=True).values_list('user', flat=True).distinct()
        
        return {
            'total_tenants': tenants.count(),
            'active_tenants': active_tenants.count(),
            'inactive_tenants': tenants.filter(is_active=False).count(),
            'total_sites': sites.count(),
            'total_users': len(users),
            'platform_uptime': 'N/A',  # À implémenter selon les besoins
            'last_updated': timezone.now()
        }
        
    except Exception as e:
        print(f"❌ Erreur lors de la récupération des statistiques: {e}")
        return None
