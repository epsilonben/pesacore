/**
 * Composant de navigation protégé par permissions
 */
import React from 'react';
import { PermissionGuard } from './PermissionGuard';
import { PERMISSIONS } from '../../services/permissions';

interface ProtectedNavItemProps {
  children: React.ReactNode;
  permission?: string;
  permissions?: string[];
  requireAll?: boolean;
  role?: string;
  roles?: string[];
  requireAnyRole?: boolean;
  fallback?: React.ReactNode;
  className?: string;
}

export const ProtectedNavItem: React.FC<ProtectedNavItemProps> = ({
  children,
  permission,
  permissions,
  requireAll = false,
  role,
  roles,
  requireAnyRole = false,
  fallback = null,
  className = ''
}) => {
  return (
    <PermissionGuard
      permission={permission}
      permissions={permissions}
      requireAll={requireAll}
      role={role}
      roles={roles}
      requireAnyRole={requireAnyRole}
      fallback={fallback}
    >
      <div className={className}>
        {children}
      </div>
    </PermissionGuard>
  );
};

// Composants de commodité pour des cas d'usage courants
export const AdminNavItem: React.FC<{ children: React.ReactNode; className?: string }> = ({ 
  children, 
  className = '' 
}) => (
  <ProtectedNavItem 
    permission={PERMISSIONS.USER_MANAGEMENT_VIEW}
    className={className}
  >
    {children}
  </ProtectedNavItem>
);

export const WeighingNavItem: React.FC<{ children: React.ReactNode; className?: string }> = ({ 
  children, 
  className = '' 
}) => (
  <ProtectedNavItem 
    permission={PERMISSIONS.WEIGHING_VIEW}
    className={className}
  >
    {children}
  </ProtectedNavItem>
);

export const StatisticsNavItem: React.FC<{ children: React.ReactNode; className?: string }> = ({ 
  children, 
  className = '' 
}) => (
  <ProtectedNavItem 
    permission={PERMISSIONS.STATISTICS_VIEW}
    className={className}
  >
    {children}
  </ProtectedNavItem>
);

export const StockNavItem: React.FC<{ children: React.ReactNode; className?: string }> = ({ 
  children, 
  className = '' 
}) => (
  <ProtectedNavItem 
    permission={PERMISSIONS.STOCK_VIEW}
    className={className}
  >
    {children}
  </ProtectedNavItem>
);

export default ProtectedNavItem;
