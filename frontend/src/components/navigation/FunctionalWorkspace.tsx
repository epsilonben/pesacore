import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { ArrowLeftIcon } from '@heroicons/react/24/outline';
import { usePermissions } from '@/hooks/usePermissions';
import {
  getBreadcrumb,
  getCategoryByPath,
  matchPermission,
  type NavCategory,
} from '@/navigation/navConfig';

interface FunctionalWorkspaceProps {
  children: React.ReactNode;
}

const FunctionalWorkspace: React.FC<FunctionalWorkspaceProps> = ({ children }) => {
  const location = useLocation();
  const { hasPermission } = usePermissions();
  const category = getCategoryByPath(location.pathname) as NavCategory | undefined;
  const crumbs = getBreadcrumb(location.pathname);
  const path = location.pathname.split('?')[0];

  // Pas de menu secondaire sur dashboard ou hubs
  const isHub = category && category.href === path;
  const isDashboard = path === '/dashboard' || path === '/';
  if (!category || isHub || isDashboard || category.items.length === 0) {
    return <>{children}</>;
  }

  const items = category.items.filter(
    (item) => item.status !== 'coming_soon' && matchPermission(hasPermission, item.permission)
  );

  const isItemActive = (href: string) => {
    const itemPath = href.split('?')[0];
    return path === itemPath || path.startsWith(`${itemPath}/`);
  };

  return (
    <div className="flex flex-1 min-h-0 w-full">
      {/* Menu secondaire */}
      <aside className="hidden md:flex w-56 shrink-0 flex-col border-r border-app-line bg-app-sidebar">
        <div className="p-3 border-b border-app-line">
          <Link
            to={category.href}
            className="inline-flex items-center gap-1.5 text-xs font-medium text-signal-teal hover:text-signal-teal-dark"
          >
            <ArrowLeftIcon className="h-3.5 w-3.5" />
            Toutes les {category.label.toLowerCase()}
          </Link>
          <p className="mt-2 text-[11px] font-semibold uppercase tracking-wider text-app-muted">
            {category.label}
          </p>
        </div>
        <nav className="flex-1 overflow-y-auto p-2 space-y-0.5">
          {items.map((item) => {
            const active = isItemActive(item.href);
            return (
              <Link
                key={item.id}
                to={item.href}
                className={`flex items-center gap-2.5 px-3 py-2 rounded-md text-sm transition-colors ${
                  active
                    ? 'bg-white text-core-navy font-semibold shadow-card'
                    : 'text-[#5B6575] hover:bg-white/70'
                }`}
              >
                <item.icon className={`h-4 w-4 shrink-0 ${active ? 'text-signal-teal' : 'text-[#7A8698]'}`} />
                <span className="truncate">{item.label}</span>
              </Link>
            );
          })}
        </nav>
      </aside>

      <div className="flex-1 min-w-0 flex flex-col">
        {/* Fil d'Ariane */}
        <div className="px-4 md:px-6 py-2 bg-white border-b border-gray-100 flex items-center gap-2 text-xs text-gray-500 overflow-x-auto">
          {crumbs.map((c, i) => (
            <React.Fragment key={`${c.label}-${i}`}>
              {i > 0 && <span className="text-gray-300">/</span>}
              {c.href && i < crumbs.length - 1 ? (
                <Link to={c.href} className="hover:text-signal-teal whitespace-nowrap">
                  {c.label}
                </Link>
              ) : (
                <span className="text-core-navy font-medium whitespace-nowrap">{c.label}</span>
              )}
            </React.Fragment>
          ))}
        </div>

        {/* Raccourcis secondaires mobile */}
        <div className="md:hidden px-3 py-2 bg-white border-b border-gray-100 flex gap-2 overflow-x-auto">
          <Link
            to={category.href}
            className="shrink-0 text-xs px-3 py-1.5 rounded-full border border-signal-teal/30 text-signal-teal"
          >
            ← {category.label}
          </Link>
          {items.slice(0, 6).map((item) => (
            <Link
              key={item.id}
              to={item.href}
              className={`shrink-0 text-xs px-3 py-1.5 rounded-full border ${
                isItemActive(item.href)
                  ? 'bg-signal-teal text-white border-signal-teal'
                  : 'border-gray-200 text-gray-600'
              }`}
            >
              {item.label}
            </Link>
          ))}
        </div>

        <div className="flex-1 min-h-0 overflow-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="mx-auto w-full max-w-6xl">{children}</div>
        </div>
      </div>
    </div>
  );
};

export default FunctionalWorkspace;
