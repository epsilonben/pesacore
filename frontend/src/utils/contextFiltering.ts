/**
 * Utilitaires pour le filtrage contextuel des données selon le niveau de l'utilisateur
 */

import { usePermissions } from '@/hooks/usePermissions';

export interface UserContext {
  level: 'PLATFORM' | 'TENANT' | 'SITE' | 'OPERATIONAL';
  tenantId?: string;
  tenantCode?: string;
  siteId?: string;
  siteCode?: string;
  canAccessAllTenants: boolean;
  canAccessAllSites: boolean;
}

/**
 * Détermine le contexte de l'utilisateur selon ses rôles et permissions
 */
export const getUserContext = (): UserContext => {
  const { 
    isPlatformSuperAdmin, 
    isPlatformAdmin, 
    isPlatformSupport,
    isTenantOwner,
    isTenantAdmin,
    isTenantManager,
    isSiteAdmin,
    isSiteManager,
    isSiteSupervisor
  } = usePermissions();

  // Récupérer les informations de contexte depuis le localStorage ou l'API
  const activeTenant = localStorage.getItem('activeTenant');
  const activeSite = localStorage.getItem('activeSite');
  
  let tenantInfo = null;
  let siteInfo = null;
  
  try {
    tenantInfo = activeTenant ? JSON.parse(activeTenant) : null;
    siteInfo = activeSite ? JSON.parse(activeSite) : null;
  } catch (error) {
    console.warn('Erreur lors du parsing des informations de contexte:', error);
  }

  // Déterminer le niveau de l'utilisateur
  if (isPlatformSuperAdmin() || isPlatformAdmin() || isPlatformSupport()) {
    return {
      level: 'PLATFORM',
      tenantId: tenantInfo?.id,
      tenantCode: tenantInfo?.code,
      siteId: siteInfo?.id,
      siteCode: siteInfo?.code,
      canAccessAllTenants: true,
      canAccessAllSites: true
    };
  }

  if (isTenantOwner() || isTenantAdmin() || isTenantManager()) {
    return {
      level: 'TENANT',
      tenantId: tenantInfo?.id,
      tenantCode: tenantInfo?.code,
      siteId: siteInfo?.id,
      siteCode: siteInfo?.code,
      canAccessAllTenants: false,
      canAccessAllSites: true // Peut gérer plusieurs sites du tenant
    };
  }

  if (isSiteAdmin() || isSiteManager() || isSiteSupervisor()) {
    return {
      level: 'SITE',
      tenantId: tenantInfo?.id,
      tenantCode: tenantInfo?.code,
      siteId: siteInfo?.id,
      siteCode: siteInfo?.code,
      canAccessAllTenants: false,
      canAccessAllSites: false // Limité à son site
    };
  }

  // Rôles opérationnels (OPERATOR, QUALITY_AGENT, STORE_MANAGER, VIEWER)
  return {
    level: 'OPERATIONAL',
    tenantId: tenantInfo?.id,
    tenantCode: tenantInfo?.code,
    siteId: siteInfo?.id,
    siteCode: siteInfo?.code,
    canAccessAllTenants: false,
    canAccessAllSites: false // Limité à son site uniquement
  };
};

/**
 * Génère les paramètres de filtrage pour les requêtes API selon le contexte
 */
export const getApiFilterParams = (): Record<string, any> => {
  const context = getUserContext();
  
  const params: Record<string, any> = {};

  switch (context.level) {
    case 'PLATFORM':
      // Les utilisateurs de plateforme peuvent voir toutes les données
      // Pas de filtrage nécessaire
      break;
      
    case 'TENANT':
      // Filtrer par tenant uniquement
      if (context.tenantId) {
        params.tenant_id = context.tenantId;
      }
      if (context.tenantCode) {
        params.tenant_code = context.tenantCode;
      }
      break;
      
    case 'SITE':
    case 'OPERATIONAL':
      // Filtrer par site uniquement
      if (context.siteId) {
        params.site_id = context.siteId;
      }
      if (context.siteCode) {
        params.site_code = context.siteCode;
      }
      // Inclure aussi le tenant pour le contexte
      if (context.tenantId) {
        params.tenant_id = context.tenantId;
      }
      break;
  }

  return params;
};

/**
 * Génère les headers de contexte pour les requêtes API
 */
export const getContextHeaders = (): Record<string, string> => {
  const context = getUserContext();
  
  const headers: Record<string, string> = {};

  if (context.tenantId) {
    headers['x-tenant-id'] = context.tenantId;
  }
  if (context.tenantCode) {
    headers['x-tenant-code'] = context.tenantCode;
  }
  if (context.siteId) {
    headers['x-site-id'] = context.siteId;
  }
  if (context.siteCode) {
    headers['x-site-code'] = context.siteCode;
  }

  return headers;
};

/**
 * Vérifie si l'utilisateur peut accéder à un tenant spécifique
 */
export const canAccessTenant = (tenantId: string): boolean => {
  const context = getUserContext();
  
  if (context.canAccessAllTenants) {
    return true;
  }
  
  return context.tenantId === tenantId;
};

/**
 * Vérifie si l'utilisateur peut accéder à un site spécifique
 */
export const canAccessSite = (siteId: string, tenantId?: string): boolean => {
  const context = getUserContext();
  
  if (context.canAccessAllSites) {
    return true;
  }
  
  // Vérifier que le site appartient au tenant de l'utilisateur
  if (tenantId && context.tenantId !== tenantId) {
    return false;
  }
  
  return context.siteId === siteId;
};

/**
 * Filtre une liste d'éléments selon le contexte de l'utilisateur
 */
export const filterByContext = <T extends { tenant_id?: string; site_id?: string; tenant?: { id: string }; site?: { id: string } }>(
  items: T[]
): T[] => {
  return items.filter(item => {
    // Vérifier l'accès au tenant
    const itemTenantId = item.tenant_id || item.tenant?.id;
    if (itemTenantId && !canAccessTenant(itemTenantId)) {
      return false;
    }
    
    // Vérifier l'accès au site
    const itemSiteId = item.site_id || item.site?.id;
    if (itemSiteId && !canAccessSite(itemSiteId, itemTenantId)) {
      return false;
    }
    
    return true;
  });
};

/**
 * Hook pour utiliser le contexte de filtrage
 */
export const useContextFiltering = () => {
  const context = getUserContext();
  
  return {
    context,
    getApiFilterParams,
    getContextHeaders,
    canAccessTenant,
    canAccessSite,
    filterByContext
  };
};
