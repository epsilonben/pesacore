import React from 'react';
import { Link } from 'react-router-dom';
import { usePermissions } from '@/hooks/usePermissions';
import { PermissionCode } from '@/types/permissions';

interface NavigationItemProps {
  item: {
    name: string;
    href: string;
    icon?: React.ComponentType<{ className?: string }>;
    permission?: PermissionCode;
    highlight?: boolean;
  };
  isActive: boolean;
  onClick?: () => void;
  className?: string;
  iconClassName?: string;
  textClassName?: string;
}

const NavigationItem: React.FC<NavigationItemProps> = ({
  item,
  isActive,
  onClick,
  className = '',
  iconClassName = 'h-5 w-5 text-bright-orange',
  textClassName = 'font-medium text-dark-black'
}) => {
  const { hasPermission } = usePermissions();

  // Si une permission est définie et que l'utilisateur ne l'a pas, ne pas afficher l'item
  if (item.permission && !hasPermission(item.permission)) {
    return null;
  }

  const baseClasses = `nav-item flex items-center space-x-3 p-3 rounded-lg cursor-pointer transition-all ${
    isActive
      ? 'active-nav bg-orange-50 border-l-4 border-bright-orange'
      : item.highlight
      ? 'bg-gradient-to-r from-bright-orange/10 to-forest-green/10 border-l-4 border-bright-orange shadow-sm hover:from-bright-orange/15 hover:to-forest-green/15'
      : 'hover:bg-orange-50 hover:border-l-4 hover:border-bright-orange'
  }`;

  return (
    <Link
      to={item.href}
      onClick={onClick}
      className={`${baseClasses} ${className}`}
    >
      {item.icon && <item.icon className={iconClassName} />}
      <span className={textClassName}>
        {item.name}
      </span>
    </Link>
  );
};

export default NavigationItem;
