"""
Configuration des permissions pour les endpoints de l'API.
"""
from core.permissions import (
    IsPlatformSuperAdmin, IsPlatformAdmin, IsPlatformSupport,
    IsTenantOwner, IsTenantAdmin, IsTenantManager,
    IsSiteAdmin, IsSiteManager, IsSiteSupervisor, IsOperator, IsViewer,
    HasPermission, HasAnyPermission, HasAllPermissions,
    CanManageWeighing, CanManageStock, CanGenerateTickets, CanExportData, CanManageUsers
)


# Configuration des permissions par endpoint
PERMISSION_CONFIG = {
    # ============================================================================
    # ENDPOINTS DE PLATEFORME
    # ============================================================================
    'platform': {
        'tenants': {
            'list': [IsPlatformSuperAdmin, IsPlatformAdmin],
            'create': [IsPlatformSuperAdmin, IsPlatformAdmin],
            'retrieve': [IsPlatformSuperAdmin, IsPlatformAdmin, IsPlatformSupport],
            'update': [IsPlatformSuperAdmin, IsPlatformAdmin],
            'destroy': [IsPlatformSuperAdmin],
            'block': [IsPlatformSuperAdmin, IsPlatformAdmin],
            'activate': [IsPlatformSuperAdmin, IsPlatformAdmin],
        },
        'platform-users': {
            'list': [IsPlatformSuperAdmin, IsPlatformAdmin],
            'create': [IsPlatformSuperAdmin, IsPlatformAdmin],
            'retrieve': [IsPlatformSuperAdmin, IsPlatformAdmin, IsPlatformSupport],
            'update': [IsPlatformSuperAdmin, IsPlatformAdmin],
            'destroy': [IsPlatformSuperAdmin],
        },
        'platform-config': {
            'list': [IsPlatformSuperAdmin, IsPlatformAdmin, IsPlatformSupport],
            'update': [IsPlatformSuperAdmin, IsPlatformAdmin],
        },
        'audit-logs': {
            'list': [IsPlatformSuperAdmin],
            'retrieve': [IsPlatformSuperAdmin],
        },
    },
    
    # ============================================================================
    # ENDPOINTS DE TENANT
    # ============================================================================
    'tenant': {
        'sites': {
            'list': [IsTenantOwner, IsTenantAdmin, IsTenantManager],
            'create': [IsTenantOwner, IsTenantAdmin],
            'retrieve': [IsTenantOwner, IsTenantAdmin, IsTenantManager],
            'update': [IsTenantOwner, IsTenantAdmin],
            'destroy': [IsTenantOwner],
            'assign-users': [IsTenantOwner, IsTenantAdmin],
            'manage-roles': [IsTenantOwner, IsTenantAdmin],
        },
        'tenant-users': {
            'list': [IsTenantOwner, IsTenantAdmin, IsTenantManager],
            'create': [IsTenantOwner, IsTenantAdmin],
            'retrieve': [IsTenantOwner, IsTenantAdmin, IsTenantManager],
            'update': [IsTenantOwner, IsTenantAdmin],
            'destroy': [IsTenantOwner],
            'assign-roles': [IsTenantOwner, IsTenantAdmin],
        },
    },
    
    # ============================================================================
    # ENDPOINTS DE PESÉE
    # ============================================================================
    'weighing': {
        'pesees': {
            'list': [HasPermission('weighing.read')],
            'create': [HasPermission('weighing.create')],
            'retrieve': [HasPermission('weighing.read')],
            'update': [HasPermission('weighing.update')],
            'destroy': [HasPermission('weighing.delete')],
            'cancel': [HasPermission('weighing.cancel')],
            'approve': [HasPermission('weighing.approve')],
            'reject': [HasPermission('weighing.reject')],
        },
        'products': {
            'list': [HasPermission('product.read')],
            'create': [HasPermission('product.create')],
            'retrieve': [HasPermission('product.read')],
            'update': [HasPermission('product.update')],
            'destroy': [HasPermission('product.delete')],
        },
        'vehicles': {
            'list': [HasPermission('vehicle.read')],
            'create': [HasPermission('vehicle.create')],
            'retrieve': [HasPermission('vehicle.read')],
            'update': [HasPermission('vehicle.update')],
            'destroy': [HasPermission('vehicle.delete')],
        },
        'drivers': {
            'list': [HasPermission('driver.read')],
            'create': [HasPermission('driver.create')],
            'retrieve': [HasPermission('driver.read')],
            'update': [HasPermission('driver.update')],
            'destroy': [HasPermission('driver.delete')],
        },
        'tickets': {
            'list': [HasPermission('ticket.read')],
            'create': [HasPermission('ticket.create')],
            'retrieve': [HasPermission('ticket.read')],
            'update': [HasPermission('ticket.update')],
            'destroy': [HasPermission('ticket.delete')],
            'generate': [HasPermission('ticket.generate')],
            'print': [HasPermission('ticket.print')],
        },
        'statistics': {
            'list': [HasPermission('statistics.read')],
            'general': [HasPermission('statistics.read')],
            'time-series': [HasPermission('statistics.read')],
            'export': [HasPermission('export.excel'), HasPermission('export.pdf')],
        },
    },
    
    # ============================================================================
    # ENDPOINTS DE STOCK
    # ============================================================================
    'stock': {
        'movements': {
            'list': [HasPermission('stock.read')],
            'create': [HasPermission('stock.create')],
            'retrieve': [HasPermission('stock.read')],
            'update': [HasPermission('stock.update')],
            'destroy': [HasPermission('stock.delete')],
        },
        'inventory': {
            'list': [HasPermission('stock.read')],
            'retrieve': [HasPermission('stock.read')],
            'update': [HasPermission('stock.update')],
        },
    },
    
    # ============================================================================
    # ENDPOINTS DE QUALITÉ
    # ============================================================================
    'quality': {
        'analyses': {
            'list': [HasPermission('quality.read')],
            'create': [HasPermission('quality.create')],
            'retrieve': [HasPermission('quality.read')],
            'update': [HasPermission('quality.update')],
            'destroy': [HasPermission('quality.delete')],
        },
        'rejections': {
            'list': [HasPermission('rejection.read')],
            'create': [HasPermission('rejection.create')],
            'retrieve': [HasPermission('rejection.read')],
            'update': [HasPermission('rejection.update')],
            'destroy': [HasPermission('rejection.delete')],
        },
    },
    
    # ============================================================================
    # ENDPOINTS D'ADMINISTRATION
    # ============================================================================
    'administration': {
        'users': {
            'list': [HasPermission('user.read')],
            'create': [HasPermission('user.create')],
            'retrieve': [HasPermission('user.read')],
            'update': [HasPermission('user.update')],
            'destroy': [HasPermission('user.delete')],
            'assign-roles': [HasPermission('user.assign_roles')],
            'remove-roles': [HasPermission('user.remove_roles')],
        },
        'roles': {
            'list': [HasPermission('role.read')],
            'create': [HasPermission('role.create')],
            'retrieve': [HasPermission('role.read')],
            'update': [HasPermission('role.update')],
            'destroy': [HasPermission('role.delete')],
        },
        'permissions': {
            'list': [HasPermission('permission.read')],
            'create': [HasPermission('permission.create')],
            'retrieve': [HasPermission('permission.read')],
            'update': [HasPermission('permission.update')],
            'destroy': [HasPermission('permission.delete')],
        },
        'audit': {
            'list': [HasPermission('audit.read')],
            'retrieve': [HasPermission('audit.read')],
        },
        'settings': {
            'list': [HasPermission('settings.read')],
            'update': [HasPermission('settings.update')],
        },
    },
}


def get_permissions_for_endpoint(app_name, model_name, action):
    """
    Récupérer les permissions pour un endpoint spécifique.
    
    Args:
        app_name (str): Nom de l'application (ex: 'weighing', 'administration')
        model_name (str): Nom du modèle (ex: 'pesees', 'users')
        action (str): Action HTTP (ex: 'list', 'create', 'retrieve')
    
    Returns:
        list: Liste des classes de permissions
    """
    try:
        return PERMISSION_CONFIG.get(app_name, {}).get(model_name, {}).get(action, [])
    except (KeyError, AttributeError):
        return []


def get_permissions_for_viewset(viewset_class, action):
    """
    Récupérer les permissions pour un ViewSet et une action.
    
    Args:
        viewset_class: Classe du ViewSet
        action (str): Action HTTP
    
    Returns:
        list: Liste des classes de permissions
    """
    # Extraire le nom de l'app et du modèle depuis la classe
    module_name = viewset_class.__module__
    app_name = module_name.split('.')[1] if '.' in module_name else 'core'
    
    # Convertir le nom de la classe en nom de modèle
    class_name = viewset_class.__name__.replace('ViewSet', '').lower()
    model_name = f"{class_name}s"  # Ajouter 's' pour le pluriel
    
    return get_permissions_for_endpoint(app_name, model_name, action)


def apply_permissions_to_viewset(viewset_class):
    """
    Appliquer automatiquement les permissions à un ViewSet.
    
    Args:
        viewset_class: Classe du ViewSet à modifier
    
    Returns:
        class: ViewSet modifié avec les permissions
    """
    original_get_permissions = viewset_class.get_permissions
    
    def get_permissions(self):
        # Récupérer les permissions configurées
        configured_permissions = get_permissions_for_viewset(viewset_class, self.action)
        
        if configured_permissions:
            return [permission() for permission in configured_permissions]
        
        # Fallback vers la méthode originale
        return original_get_permissions()
    
    # Appliquer la nouvelle méthode
    viewset_class.get_permissions = get_permissions
    
    return viewset_class


# Décorateur pour appliquer les permissions automatiquement
def with_permissions(app_name=None, model_name=None):
    """
    Décorateur pour appliquer les permissions à un ViewSet.
    
    Args:
        app_name (str): Nom de l'application (optionnel)
        model_name (str): Nom du modèle (optionnel)
    
    Returns:
        function: Décorateur
    """
    def decorator(viewset_class):
        def get_permissions(self):
            # Utiliser les paramètres du décorateur ou extraire automatiquement
            target_app = app_name or viewset_class.__module__.split('.')[1]
            target_model = model_name or f"{viewset_class.__name__.replace('ViewSet', '').lower()}s"
            
            configured_permissions = get_permissions_for_endpoint(target_app, target_model, self.action)
            
            if configured_permissions:
                return [permission() for permission in configured_permissions]
            
            # Fallback vers les permissions par défaut
            return [IsAuthenticated()]
        
        viewset_class.get_permissions = get_permissions
        return viewset_class
    
    return decorator
