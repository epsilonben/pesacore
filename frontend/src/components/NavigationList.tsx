import React from 'react';
import { useLocation } from 'react-router-dom';
import NavigationItem from './NavigationItem';
import { PermissionCode } from '@/types/permissions';

interface NavigationItemType {
  name: string;
  href: string;
  icon?: React.ComponentType<{ className?: string }>;
  permission?: PermissionCode;
  highlight?: boolean;
}

interface NavigationListProps {
  items: NavigationItemType[];
  onItemClick?: (item: NavigationItemType) => void;
  className?: string;
  itemClassName?: string;
  iconClassName?: string;
  textClassName?: string;
}

const NavigationList: React.FC<NavigationListProps> = ({
  items,
  onItemClick,
  className = '',
  itemClassName = '',
  iconClassName = 'h-5 w-5 text-bright-orange',
  textClassName = 'font-medium text-dark-black'
}) => {
  const location = useLocation();

  const isActiveRoute = (href: string) => {
    return location.pathname === href;
  };

  return (
    <div className={className}>
      {items.map((item) => (
        <NavigationItem
          key={item.name}
          item={item}
          isActive={isActiveRoute(item.href)}
          onClick={() => onItemClick?.(item)}
          className={itemClassName}
          iconClassName={iconClassName}
          textClassName={textClassName}
        />
      ))}
    </div>
  );
};

export default NavigationList;
