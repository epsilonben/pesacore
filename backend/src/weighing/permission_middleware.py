"""
Middleware pour la gestion des permissions.
"""
import logging
from django.http import JsonResponse
from django.core.exceptions import PermissionDenied
from django.utils.deprecation import MiddlewareMixin
from django.urls import resolve, Resolver404
from django.conf import settings

from .permissions import PermissionManager, Permissions

logger = logging.getLogger(__name__)


class PermissionMiddleware(MiddlewareMixin):
    """Middleware pour vérifier les permissions sur les routes API."""
    
    # Routes qui ne nécessitent pas de vérification de permissions
    EXEMPT_ROUTES = [
        'admin:login',
        'admin:logout',
        'api:auth:login',
        'api:auth:logout',
        'api:auth:refresh',
        'api:auth:register',
        'api:health:check',
    ]
    
    # Mapping des routes vers les permissions requises
    ROUTE_PERMISSIONS = {
        # Gestion des utilisateurs
        'api:users:list': Permissions.USER_MANAGEMENT_VIEW,
        'api:users:create': Permissions.USER_MANAGEMENT_CREATE,
        'api:users:retrieve': Permissions.USER_MANAGEMENT_VIEW,
        'api:users:update': Permissions.USER_MANAGEMENT_EDIT,
        'api:users:destroy': Permissions.USER_MANAGEMENT_DELETE,
        
        # Gestion des rôles
        'api:roles:list': Permissions.USER_MANAGEMENT_VIEW,
        'api:roles:create': Permissions.USER_MANAGEMENT_ASSIGN_ROLES,
        'api:roles:retrieve': Permissions.USER_MANAGEMENT_VIEW,
        'api:roles:update': Permissions.USER_MANAGEMENT_ASSIGN_ROLES,
        'api:roles:destroy': Permissions.USER_MANAGEMENT_ASSIGN_ROLES,
        
        # Gestion des permissions
        'api:permissions:list': Permissions.USER_MANAGEMENT_VIEW,
        'api:permissions:retrieve': Permissions.USER_MANAGEMENT_VIEW,
        
        # Pesées
        'api:weighing:pesee:list': Permissions.WEIGHING_VIEW,
        'api:weighing:pesee:create': Permissions.WEIGHING_CREATE,
        'api:weighing:pesee:retrieve': Permissions.WEIGHING_VIEW,
        'api:weighing:pesee:update': Permissions.WEIGHING_EDIT,
        'api:weighing:pesee:destroy': Permissions.WEIGHING_DELETE,
        'api:weighing:pesee:cancel': Permissions.WEIGHING_CANCEL,
        'api:weighing:pesee:complete': Permissions.WEIGHING_COMPLETE,
        
        # Analyse qualité
        'api:quality:analysis:list': Permissions.QUALITY_ANALYSIS_VIEW,
        'api:quality:analysis:create': Permissions.QUALITY_ANALYSIS_CREATE,
        'api:quality:analysis:retrieve': Permissions.QUALITY_ANALYSIS_VIEW,
        'api:quality:analysis:update': Permissions.QUALITY_ANALYSIS_EDIT,
        'api:quality:analysis:approve': Permissions.QUALITY_ANALYSIS_APPROVE,
        'api:quality:analysis:reject': Permissions.QUALITY_ANALYSIS_REJECT,
        
        # Gestion du stock
        'api:stock:list': Permissions.STOCK_VIEW,
        'api:stock:create': Permissions.STOCK_CREATE,
        'api:stock:retrieve': Permissions.STOCK_VIEW,
        'api:stock:update': Permissions.STOCK_EDIT,
        'api:stock:destroy': Permissions.STOCK_DELETE,
        'api:stock:movements': Permissions.STOCK_MANAGE_MOVEMENTS,
        'api:stock:warehouses': Permissions.STOCK_MANAGE_WAREHOUSES,
        
        # Statistiques
        'api:statistics:list': Permissions.STATISTICS_VIEW,
        'api:statistics:export': Permissions.STATISTICS_EXPORT,
        'api:statistics:advanced': Permissions.STATISTICS_ADVANCED,
        
        # Export
        'api:export:excel': Permissions.EXPORT_EXCEL,
        'api:export:pdf': Permissions.EXPORT_PDF,
        'api:export:csv': Permissions.EXPORT_CSV,
        
        # Configuration système
        'api:config:view': Permissions.SYSTEM_CONFIG_VIEW,
        'api:config:edit': Permissions.SYSTEM_CONFIG_EDIT,
        'api:config:sites': Permissions.SYSTEM_CONFIG_MANAGE_SITES,
        'api:config:tenants': Permissions.SYSTEM_CONFIG_MANAGE_TENANTS,
        
        # Multi-sites
        'api:multisite:list': Permissions.MULTI_SITE_VIEW,
        'api:multisite:manage': Permissions.MULTI_SITE_MANAGE,
        'api:multisite:switch': Permissions.MULTI_SITE_SWITCH,
        
        # Audit
        'api:audit:logs': Permissions.AUDIT_LOGS,
        'api:audit:reports': Permissions.AUDIT_REPORTS,
    }
    
    def process_request(self, request):
        """Traite la requête pour vérifier les permissions."""
        # Ignorer les requêtes non-API
        if not request.path.startswith('/api/'):
            return None
        
        # Ignorer les requêtes OPTIONS (CORS)
        if request.method == 'OPTIONS':
            return None
        
        # Vérifier si l'utilisateur est authentifié
        if not request.user.is_authenticated:
            return JsonResponse(
                {'error': 'Authentification requise'}, 
                status=401
            )
        
        # Vérifier l'accès général à l'application
        if not PermissionManager.has_permission(request.user, Permissions.ACCESS_APPLICATION):
            return JsonResponse(
                {'error': 'Accès refusé à l\'application'}, 
                status=403
            )
        
        # Résoudre la route
        try:
            resolved = resolve(request.path)
            route_name = resolved.route_name or f"{resolved.namespace}:{resolved.url_name}"
        except Resolver404:
            # Route non trouvée, laisser passer (gestion par Django)
            return None
        
        # Vérifier si la route est exempte
        if route_name in self.EXEMPT_ROUTES:
            return None
        
        # Vérifier les permissions spécifiques à la route
        required_permission = self.ROUTE_PERMISSIONS.get(route_name)
        if required_permission:
            if not PermissionManager.has_permission(request.user, required_permission):
                # Logger l'accès refusé
                PermissionManager.log_permission_access(
                    request.user,
                    required_permission,
                    False,
                    self.get_client_ip(request),
                    request.META.get('HTTP_USER_AGENT', '')
                )
                
                return JsonResponse(
                    {
                        'error': 'Permission insuffisante',
                        'required_permission': required_permission,
                        'route': route_name
                    }, 
                    status=403
                )
            else:
                # Logger l'accès accordé
                PermissionManager.log_permission_access(
                    request.user,
                    required_permission,
                    True,
                    self.get_client_ip(request),
                    request.META.get('HTTP_USER_AGENT', '')
                )
        
        return None
    
    def get_client_ip(self, request):
        """Récupère l'adresse IP du client."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class PermissionContextMiddleware(MiddlewareMixin):
    """Middleware pour ajouter les informations de permissions au contexte."""
    
    def process_request(self, request):
        """Ajoute les permissions de l'utilisateur au contexte de la requête."""
        if request.user.is_authenticated:
            # Ajouter les permissions de l'utilisateur au contexte
            request.user_permissions = PermissionManager.get_user_permission_codes(request.user)
            request.user_roles = [role.name for role in PermissionManager.get_user_roles(request.user)]
            
            # Ajouter des méthodes utilitaires
            request.has_permission = lambda perm: PermissionManager.has_permission(request.user, perm)
            request.has_any_permission = lambda perms: PermissionManager.has_any_permission(request.user, perms)
            request.has_all_permissions = lambda perms: PermissionManager.has_all_permissions(request.user, perms)
        
        return None
