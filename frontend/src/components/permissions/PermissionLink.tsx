/**
 * Lien qui s'active/désactive selon les permissions.
 */
import React from 'react';
import { Link, LinkProps } from 'react-router-dom';
import { usePermissions } from '@/hooks/usePermissions';
import { PermissionCode, PlatformRoleName, OperationalRoleName } from '@/types/permissions';

interface PermissionLinkProps extends Omit<LinkProps, 'to'> {
  to: string;
  permission?: PermissionCode;
  permissions?: PermissionCode[];
  role?: PlatformRoleName | OperationalRoleName;
  roles?: (PlatformRoleName | OperationalRoleName)[];
  requireAll?: boolean;
  disabledMessage?: string;
  children: React.ReactNode;
  fallback?: React.ReactNode;
}

const PermissionLink: React.FC<PermissionLinkProps> = ({
  to,
  permission,
  permissions = [],
  role,
  roles = [],
  requireAll = false,
  disabledMessage = "Permission insuffisante",
  children,
  fallback = null,
  className = '',
  ...props
}) => {
  const { 
    hasPermission, 
    hasAnyPermission, 
    hasAllPermissions,
    hasRole,
    hasAnyRole,
    hasAllRoles,
    loading 
  } = usePermissions();

  // Si en cours de chargement, ne rien afficher
  if (loading) {
    return null;
  }

  let hasAccess = false;

  // Vérifier les permissions
  if (permission) {
    hasAccess = hasPermission(permission);
  } else if (permissions.length > 0) {
    hasAccess = requireAll 
      ? hasAllPermissions(permissions)
      : hasAnyPermission(permissions);
  }

  // Vérifier les rôles
  if (role) {
    hasAccess = hasRole(role);
  } else if (roles.length > 0) {
    hasAccess = requireAll 
      ? hasAllRoles(roles)
      : hasAnyRole(roles);
  }

  // Si pas de permission/rôle spécifié, autoriser l'accès
  if (!permission && permissions.length === 0 && !role && roles.length === 0) {
    hasAccess = true;
  }

  if (!hasAccess) {
    if (fallback) {
      return <>{fallback}</>;
    }
    
    return (
      <span 
        className={`${className} opacity-50 cursor-not-allowed`}
        title={disabledMessage}
      >
        {children}
      </span>
    );
  }

  return (
    <Link 
      to={to} 
      className={className}
      {...props}
    >
      {children}
    </Link>
  );
};

export default PermissionLink;
