"""
Mixins for multi-tenant functionality.
"""
import logging
from django.db import models

logger = logging.getLogger(__name__)


class TenantScopedMixin:
    """
    Mixin pour filtrer automatiquement par tenant et site.
    """
    
    def get_queryset(self):
        """
        Filtrer le queryset par tenant et site actifs.
        """
        queryset = super().get_queryset()
        
        # Vérifier que le modèle a les champs tenant et site
        model = queryset.model
        has_tenant = hasattr(model, 'tenant')
        has_site = hasattr(model, 'site')
        
        if not (has_tenant or has_site):
            # Si le modèle n'a ni tenant ni site, retourner tel quel
            return queryset
        
        # Filtrer par tenant actif si disponible
        if has_tenant and hasattr(self.request, 'active_tenant') and self.request.active_tenant:
            queryset = queryset.filter(tenant=self.request.active_tenant)
            logger.debug(f"Filtered by tenant: {self.request.active_tenant.code}")
        
        # Filtrer par site actif si disponible
        if has_site and hasattr(self.request, 'active_site') and self.request.active_site:
            queryset = queryset.filter(site=self.request.active_site)
            logger.debug(f"Filtered by site: {self.request.active_site.code}")
            
        return queryset
    
    def perform_create(self, serializer):
        """
        Ajouter automatiquement tenant et site lors de la création.
        """
        # Préparer les données supplémentaires
        extra_data = {}
        
        # Ajouter tenant si le modèle l'a
        model = serializer.Meta.model
        if hasattr(model, 'tenant') and hasattr(self.request, 'active_tenant'):
            extra_data['tenant'] = self.request.active_tenant
        
        # Ajouter site si le modèle l'a
        if hasattr(model, 'site') and hasattr(self.request, 'active_site'):
            extra_data['site'] = self.request.active_site
        
        # Ajouter created_by si le modèle l'a
        if hasattr(model, 'created_by') and self.request.user.is_authenticated:
            extra_data['created_by'] = self.request.user
        
        # Sauvegarder avec les données supplémentaires
        serializer.save(**extra_data)
        logger.debug(f"Created object with tenant/site context: {extra_data}")


class TenantAwareModelMixin(models.Model):
    """
    Mixin pour les modèles qui doivent être conscients du tenant/site.
    """
    
    class Meta:
        abstract = True
    
    def save(self, *args, **kwargs):
        """
        S'assurer que tenant et site sont définis lors de la sauvegarde.
        """
        # Cette logique peut être étendue si nécessaire
        super().save(*args, **kwargs)

