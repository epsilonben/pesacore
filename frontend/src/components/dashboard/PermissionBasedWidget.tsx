/**
 * Widget de tableau de bord basé sur les permissions
 */
import React from 'react';
import { PermissionGuard } from '../common/PermissionGuard';
import { PERMISSIONS } from '../../services/permissions';

interface WidgetProps {
  title: string;
  children: React.ReactNode;
  className?: string;
}

interface PermissionBasedWidgetProps extends WidgetProps {
  permission?: string;
  permissions?: string[];
  requireAll?: boolean;
  role?: string;
  roles?: string[];
  requireAnyRole?: boolean;
  fallback?: React.ReactNode;
}

export const PermissionBasedWidget: React.FC<PermissionBasedWidgetProps> = ({
  title,
  children,
  className = '',
  permission,
  permissions,
  requireAll = false,
  role,
  roles,
  requireAnyRole = false,
  fallback = null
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
      <div className={`bg-white rounded-lg shadow p-6 ${className}`}>
        <h3 className="text-lg font-semibold text-gray-900 mb-4">{title}</h3>
        {children}
      </div>
    </PermissionGuard>
  );
};

// Widgets spécialisés pour différents modules
export const UserManagementWidget: React.FC<WidgetProps> = ({ title, children, className }) => (
  <PermissionBasedWidget
    title={title}
    className={className}
    permission={PERMISSIONS.USER_MANAGEMENT_VIEW}
  >
    {children}
  </PermissionBasedWidget>
);

export const WeighingWidget: React.FC<WidgetProps> = ({ title, children, className }) => (
  <PermissionBasedWidget
    title={title}
    className={className}
    permission={PERMISSIONS.WEIGHING_VIEW}
  >
    {children}
  </PermissionBasedWidget>
);

export const StatisticsWidget: React.FC<WidgetProps> = ({ title, children, className }) => (
  <PermissionBasedWidget
    title={title}
    className={className}
    permission={PERMISSIONS.STATISTICS_VIEW}
  >
    {children}
  </PermissionBasedWidget>
);

export const StockWidget: React.FC<WidgetProps> = ({ title, children, className }) => (
  <PermissionBasedWidget
    title={title}
    className={className}
    permission={PERMISSIONS.STOCK_VIEW}
  >
    {children}
  </PermissionBasedWidget>
);

export const QualityWidget: React.FC<WidgetProps> = ({ title, children, className }) => (
  <PermissionBasedWidget
    title={title}
    className={className}
    permission={PERMISSIONS.QUALITY_ANALYSIS_VIEW}
  >
    {children}
  </PermissionBasedWidget>
);

export const AuditWidget: React.FC<WidgetProps> = ({ title, children, className }) => (
  <PermissionBasedWidget
    title={title}
    className={className}
    permission={PERMISSIONS.AUDIT_VIEW}
  >
    {children}
  </PermissionBasedWidget>
);

// Widget pour les superutilisateurs
export const AdminWidget: React.FC<WidgetProps> = ({ title, children, className }) => (
  <PermissionBasedWidget
    title={title}
    className={className}
    permissions={[
      PERMISSIONS.USER_MANAGEMENT_VIEW,
      PERMISSIONS.SYSTEM_CONFIG_VIEW
    ]}
    requireAll={true}
  >
    {children}
  </PermissionBasedWidget>
);

export default PermissionBasedWidget;
