/**
 * Provider de permissions pour l'application
 */
import React, { createContext, useContext, useEffect, useState } from 'react';
import { permissionService, Permission, Role } from '../../services/permissions';

interface PermissionContextType {
  permissions: Permission[];
  roles: Role[];
  permissionCodes: string[];
  loading: boolean;
  error: string | null;
  hasPermission: (permissionCode: string) => boolean;
  hasAnyPermission: (permissionCodes: string[]) => boolean;
  hasAllPermissions: (permissionCodes: string[]) => boolean;
  hasRole: (roleName: string) => boolean;
  hasAnyRole: (roleNames: string[]) => boolean;
  canPerformAction: (action: string, resource: string) => boolean;
  refreshPermissions: () => Promise<void>;
}

const PermissionContext = createContext<PermissionContextType | undefined>(undefined);

export const usePermissionContext = () => {
  const context = useContext(PermissionContext);
  if (!context) {
    throw new Error('usePermissionContext must be used within a PermissionProvider');
  }
  return context;
};

interface PermissionProviderProps {
  children: React.ReactNode;
}

export const PermissionProvider: React.FC<PermissionProviderProps> = ({ children }) => {
  const [permissions, setPermissions] = useState<Permission[]>([]);
  const [roles, setRoles] = useState<Role[]>([]);
  const [permissionCodes, setPermissionCodes] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const initializePermissions = async () => {
    try {
      setLoading(true);
      setError(null);
      
      await permissionService.initializeUserPermissions();
      
      const userPermissions = permissionService.getUserPermissions();
      const userRoles = permissionService.getCurrentUserRoles();
      const userPermissionCodes = permissionService.getUserPermissionCodes();
      
      setPermissions(userPermissions);
      setRoles(userRoles);
      setPermissionCodes(userPermissionCodes);
      
      console.log('✅ Permissions initialisées:', {
        permissions: userPermissions.length,
        roles: userRoles.length,
        codes: userPermissionCodes.length
      });
      
    } catch (err) {
      console.error('❌ Erreur lors de l\'initialisation des permissions:', err);
      setError('Erreur lors du chargement des permissions');
    } finally {
      setLoading(false);
    }
  };

  const refreshPermissions = async () => {
    await permissionService.refreshUserPermissions();
    await initializePermissions();
  };

  const hasPermission = (permissionCode: string): boolean => {
    return permissionService.hasPermission(permissionCode);
  };

  const hasAnyPermission = (permissionCodes: string[]): boolean => {
    return permissionService.hasAnyPermission(permissionCodes);
  };

  const hasAllPermissions = (permissionCodes: string[]): boolean => {
    return permissionService.hasAllPermissions(permissionCodes);
  };

  const hasRole = (roleName: string): boolean => {
    return permissionService.hasRole(roleName);
  };

  const hasAnyRole = (roleNames: string[]): boolean => {
    return permissionService.hasAnyRole(roleNames);
  };

  const canPerformAction = (action: string, resource: string): boolean => {
    return permissionService.canPerformAction(action, resource);
  };

  useEffect(() => {
    initializePermissions();
  }, []);

  const value: PermissionContextType = {
    permissions,
    roles,
    permissionCodes,
    loading,
    error,
    hasPermission,
    hasAnyPermission,
    hasAllPermissions,
    hasRole,
    hasAnyRole,
    canPerformAction,
    refreshPermissions
  };

  return (
    <PermissionContext.Provider value={value}>
      {children}
    </PermissionContext.Provider>
  );
};

export default PermissionProvider;
