import React from 'react';
import { cn } from '../../utils/cn';

export interface StatusBadgeProps {
  variant: 'active' | 'blocked' | 'temp' | 'permanent' | 'inactive';
  children: React.ReactNode;
  className?: string;
}

const StatusBadge: React.FC<StatusBadgeProps> = ({ variant, children, className }) => {
  const baseClasses = 'inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium ring-1 ring-inset';
  
  const variantClasses = {
    active: 'bg-green-50 text-green-700 ring-green-200',
    blocked: 'bg-red-50 text-red-700 ring-red-200',
    temp: 'bg-amber-50 text-amber-700 ring-amber-200',
    permanent: 'bg-sky-50 text-sky-700 ring-sky-200',
    inactive: 'bg-gray-50 text-gray-700 ring-gray-200'
  };

  return (
    <span className={cn(baseClasses, variantClasses[variant], className)}>
      {children}
    </span>
  );
};

export default StatusBadge;
