"""
Permissions spécifiques au module de pesée.
"""
from core.permissions import BaseRolePermission, HasPermission
from rest_framework.permissions import IsAuthenticated


class WeighingPermissionMixin:
    """
    Mixin pour les permissions de pesée.
    """
    
    def get_permissions(self):
        """
        Définir les permissions selon l'action.
        """
        if self.action == 'list':
            permission_classes = [IsAuthenticated, HasPermission('weighing.read')]
        elif self.action == 'retrieve':
            permission_classes = [IsAuthenticated, HasPermission('weighing.read')]
        elif self.action == 'create':
            permission_classes = [IsAuthenticated, HasPermission('weighing.create')]
        elif self.action == 'update':
            permission_classes = [IsAuthenticated, HasPermission('weighing.update')]
        elif self.action == 'partial_update':
            permission_classes = [IsAuthenticated, HasPermission('weighing.update')]
        elif self.action == 'destroy':
            permission_classes = [IsAuthenticated, HasPermission('weighing.delete')]
        elif self.action == 'cancel':
            permission_classes = [IsAuthenticated, HasPermission('weighing.cancel')]
        elif self.action == 'approve':
            permission_classes = [IsAuthenticated, HasPermission('weighing.approve')]
        elif self.action == 'reject':
            permission_classes = [IsAuthenticated, HasPermission('weighing.reject')]
        else:
            permission_classes = [IsAuthenticated]
        
        return [permission() for permission in permission_classes]


class CanCreateWeighing(BaseRolePermission):
    """Permission pour créer des pesées."""
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant_id', None) or (getattr(request, 'active_tenant', None) and getattr(request.active_tenant, 'id', None))
        site_id = getattr(request, 'active_site_id', None) or (getattr(request, 'active_site', None) and getattr(request.active_site, 'id', None))
        return self.has_permission_code(request.user, 'weighing.create', tenant_id, site_id)


class CanUpdateWeighing(BaseRolePermission):
    """Permission pour modifier des pesées."""
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant_id', None) or (getattr(request, 'active_tenant', None) and getattr(request.active_tenant, 'id', None))
        site_id = getattr(request, 'active_site_id', None) or (getattr(request, 'active_site', None) and getattr(request.active_site, 'id', None))
        return self.has_permission_code(request.user, 'weighing.update', tenant_id, site_id)


class CanModifyWeighing(BaseRolePermission):
    """
    Permission pour modifier des pesées.
    - Pesées en cours : permission weighing.update / weighing.edit
    - Pesées COMPLETEE / ACHEVEE : réservé aux rôles admin
    """

    ADMIN_ROLES = {
        'PLATFORM_SUPER_ADMIN',
        'PLATFORM_ADMIN',
        'TENANT_OWNER',
        'TENANT_ADMIN',
        'SITE_ADMIN',
        'ADMINISTRATEUR',
    }

    COMPLETED_STATUSES = {'COMPLETEE', 'ACHEVEE'}

    def user_has_admin_role(self, user, tenant_id=None, site_id=None) -> bool:
        if user.is_superuser or user.is_staff:
            return True

        from core.permissions import get_user_roles
        roles = get_user_roles(user, tenant_id, site_id)
        return any(getattr(role, 'name', None) in self.ADMIN_ROLES for role in roles)

    def check_permission(self, request, view):
        """
        Vérifier si l'utilisateur a la permission 'weighing.update'.
        Pour une pesée complète, un rôle admin est également requis (has_object_permission).
        """
        import logging
        logger = logging.getLogger(__name__)

        if not request.user.is_authenticated:
            logger.warning(f"❌ CanModifyWeighing: Utilisateur non authentifié")
            return False

        tenant_id = getattr(request, 'active_tenant_id', None) or (getattr(request, 'active_tenant', None) and getattr(request.active_tenant, 'id', None))
        site_id = getattr(request, 'active_site_id', None) or (getattr(request, 'active_site', None) and getattr(request.active_site, 'id', None))

        has_permission = (
            self.has_permission_code(request.user, 'weighing.update', tenant_id, site_id)
            or self.has_permission_code(request.user, 'weighing.edit', tenant_id, site_id)
        )

        if not has_permission:
            logger.warning(f"❌ CanModifyWeighing: Permission 'weighing.update' refusée pour {request.user.username}")
        else:
            logger.info(f"✅ CanModifyWeighing: Permission 'weighing.update' accordée pour {request.user.username}")

        return has_permission

    def has_object_permission(self, request, view, obj):
        """Pour COMPLETEE/ACHEVEE, exiger un rôle admin."""
        if not self.check_permission(request, view):
            return False

        statut = getattr(obj, 'statut', None)
        if statut not in self.COMPLETED_STATUSES:
            return True

        tenant_id = getattr(request, 'active_tenant_id', None) or (getattr(request, 'active_tenant', None) and getattr(request.active_tenant, 'id', None))
        site_id = getattr(request, 'active_site_id', None) or (getattr(request, 'active_site', None) and getattr(request.active_site, 'id', None))

        if self.user_has_admin_role(request.user, tenant_id, site_id):
            return True

        import logging
        logging.getLogger(__name__).warning(
            f"❌ CanModifyWeighing: modification de pesée {statut} refusée pour {request.user.username} (admin requis)"
        )
        return False


class CanCancelWeighing(BaseRolePermission):
    """Permission pour annuler des pesées."""
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant_id', None) or (getattr(request, 'active_tenant', None) and getattr(request.active_tenant, 'id', None))
        site_id = getattr(request, 'active_site_id', None) or (getattr(request, 'active_site', None) and getattr(request.active_site, 'id', None))
        return self.has_permission_code(request.user, 'weighing.cancel', tenant_id, site_id)


class CanManageProducts(BaseRolePermission):
    """Permission pour gérer les produits."""
    
    def check_permission(self, request, view):
        tenant_id = getattr(request, 'active_tenant_id', None) or (getattr(request, 'active_tenant', None) and getattr(request.active_tenant, 'id', None))
        site_id = getattr(request, 'active_site_id', None) or (getattr(request, 'active_site', None) and getattr(request.active_site, 'id', None))
        
        if request.method in ['GET', 'HEAD', 'OPTIONS']:
            return self.has_permission_code(request.user, 'product.read', tenant_id, site_id)
        elif request.method == 'POST':
            return self.has_permission_code(request.user, 'product.create', tenant_id, site_id)
        elif request.method in ['PUT', 'PATCH']:
            return self.has_permission_code(request.user, 'product.update', tenant_id, site_id)
        elif request.method == 'DELETE':
            return self.has_permission_code(request.user, 'product.delete', tenant_id, site_id)
        
        return False