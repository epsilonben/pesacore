"""
Core middlewares for the application.
"""
import logging
from django.http import JsonResponse
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from sitesmgmt.models import Site, SiteSwitchLog
from sitesmgmt.models import UserSiteAssignment

logger = logging.getLogger(__name__)


class ActiveSiteMiddleware:
    """
    Middleware to resolve active site context from X-Active-Site header.
    Implements R16: Contexte de site obligatoire.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Skip middleware for auth endpoints
        if request.path.startswith('/api/auth/') or request.path.startswith('/admin/'):
            return self.get_response(request)
        
        # Resolve active site
        active_site = self._resolve_active_site(request)
        
        if not active_site:
            return JsonResponse({
                'error': 'Aucun site actif trouvé',
                'code': 'NO_ACTIVE_SITE'
            }, status=403)
        
        # Set active site and tenant on request
        request.active_site = active_site
        request.active_tenant = active_site.tenant
        
        # Log site context for debugging
        logger.debug(f"Active site resolved: {active_site.code} for user {getattr(request.user, 'username', 'anonymous')}")
        
        return self.get_response(request)
    
    def _resolve_active_site(self, request):
        """
        Resolve active site using priority order:
        1. X-Active-Site header
        2. User's default site
        3. First accessible site
        """
        if not hasattr(request, 'user') or not request.user.is_authenticated:
            return None
        
        # 1. Try X-Active-Site header
        active_site_code = request.headers.get('X-Active-Site')
        if active_site_code:
            try:
                site = Site.objects.get(
                    code=active_site_code,
                    is_active=True,
                    usersite_set__user=request.user,
                    usersite_set__is_active=True
                )
                return site
            except Site.DoesNotExist:
                logger.warning(f"User {request.user.username} tried to access inactive site: {active_site_code}")
                return None
        
        # 2. Try user's default site
        try:
            default_user_site = UserSiteAssignment.objects.get(
                user=request.user,
                is_default=True,
                is_active=True,
                site__is_active=True
            )
            return default_user_site.site
        except UserSiteAssignment.DoesNotExist:
            pass
        
        # 3. Try first accessible site
        try:
            first_user_site = UserSiteAssignment.objects.filter(
                user=request.user,
                is_active=True,
                site__is_active=True
            ).select_related('site').first()
            
            if first_user_site:
                return first_user_site.site
        except Exception as e:
            logger.error(f"Error resolving first accessible site for user {request.user.username}: {e}")
        
        return None


class SessionActivityMiddleware:
    """
    Middleware pour prolonger la session uniquement si l'utilisateur est actif.
    La session expire après 2 heures d'inactivité, pas après un temps fixe.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        # 2 heures d'inactivité avant expiration
        self.inactivity_timeout = timedelta(hours=2)
    
    def __call__(self, request):
        # Vérifier si l'utilisateur est authentifié
        if hasattr(request, 'user') and request.user.is_authenticated:
            try:
                from accounts.models import UserSession
                
                # Récupérer la session utilisateur actuelle
                session_key = request.session.session_key
                if session_key:
                    try:
                        user_session = UserSession.objects.get(
                            session_key=session_key,
                            user=request.user,
                            is_active=True
                        )
                        
                        # Vérifier si l'utilisateur est actif (dernière activité < 2 heures)
                        time_since_activity = timezone.now() - user_session.last_activity
                        
                        if time_since_activity < self.inactivity_timeout:
                            # L'utilisateur est actif, prolonger la session Django
                            # Mettre à jour la dernière activité
                            user_session.update_activity()
                            # Prolonger aussi expires_at
                            user_session.expires_at = timezone.now() + timedelta(days=30)
                            user_session.save(update_fields=['expires_at'])
                            
                            # Prolonger aussi la session Django en modifiant expire_date
                            # Django utilise expire_date pour déterminer quand le cookie expire
                            request.session.set_expiry(settings.SESSION_COOKIE_AGE)
                        else:
                            # L'utilisateur est inactif depuis plus de 2 heures
                            # Ne pas prolonger la session, elle expirera naturellement
                            # Optionnellement, on peut forcer l'expiration immédiate
                            pass
                            
                    except UserSession.DoesNotExist:
                        # Pas de UserSession trouvée, prolonger quand même la session Django
                        # si l'utilisateur est authentifié (pour les sessions qui n'utilisent pas UserSession)
                        request.session.set_expiry(settings.SESSION_COOKIE_AGE)
                    except Exception as e:
                        logger.error(f"Erreur dans SessionActivityMiddleware: {e}")
                        
            except ImportError:
                # Si le modèle n'est pas disponible, ignorer
                pass
        
        response = self.get_response(request)
        return response


class SiteSwitchLoggingMiddleware:
    """
    Middleware to log site switches for audit purposes.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        
        # Log site switch if X-Active-Site header changed
        if hasattr(request, 'user') and request.user.is_authenticated:
            self._log_site_switch(request)
        
        return response
    
    def _log_site_switch(self, request):
        """
        Log site switch for audit purposes.
        """
        try:
            active_site_code = request.headers.get('X-Active-Site')
            if not active_site_code:
                return
            
            # Get current active site from request
            current_site = getattr(request, 'active_site', None)
            if not current_site:
                return
            
            # Check if this is a switch (we'd need to track previous site in session)
            # For now, we'll log all site access
            SiteSwitchLog.objects.create(
                user=request.user,
                from_site=None,  # Could be enhanced with session tracking
                to_site=current_site,
                ip_address=self._get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
            
        except Exception as e:
            logger.error(f"Error logging site switch: {e}")
    
    def _get_client_ip(self, request):
        """
        Get client IP address from request.
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip 