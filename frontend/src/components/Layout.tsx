import React, { useState, useMemo, useEffect } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '@/contexts/AuthContext';
import { useWeighing } from '@/contexts/WeighingContext';
import { useNotifications } from '@/contexts/NotificationContext';
import SiteSelector from './SiteSelector';
import TenantSiteInfo from './TenantSiteInfo';
import Footer from './Footer';
import NotificationsList from './NotificationsList';
import { ConnectionStatusBadge } from './ConnectionStatusBadge';
import FunctionalWorkspace from './navigation/FunctionalWorkspace';
import ActiveCampaignBadge from './ActiveCampaignBadge';
import { usePermissions } from '@/hooks/usePermissions';
import { useOfflineStatus } from '@/hooks/useOffline';
import {
  NAV_CATEGORIES,
  matchPermission,
  getCategoryByPath,
  isCategoryHubPath,
} from '@/navigation/navConfig';
import {
  BellIcon,
  ChevronDownIcon,
  Bars3Icon,
  WifiIcon,
  MagnifyingGlassIcon,
  ArrowRightOnRectangleIcon,
  KeyIcon,
} from '@heroicons/react/24/outline';

interface LayoutProps {
  children: React.ReactNode;
}

const Layout: React.FC<LayoutProps> = ({ children }) => {
  const { user, logout } = useAuth();
  const { hasPermission, isPlatformSuperAdmin, isPlatformAdmin } = usePermissions();
  const { notifications, unreadCount, markAsRead, markAllAsRead } = useNotifications();
  const { pendingChanges } = useOfflineStatus();

  let clearWeighing: (() => void) | null = null;
  try {
    const weighingContext = useWeighing();
    clearWeighing = weighingContext.clearWeighing;
  } catch {
    console.warn('WeighingProvider not available in Layout');
  }

  const location = useLocation();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [userMenuOpen, setUserMenuOpen] = useState(false);
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const [notificationsListOpen, setNotificationsListOpen] = useState(false);
  const [search, setSearch] = useState('');

  useEffect(() => {
    setSidebarOpen(false);
    setUserMenuOpen(false);
    setNotificationsOpen(false);
    setNotificationsListOpen(false);
  }, [location.pathname]);

  const primaryNav = useMemo(() => {
    const platform = isPlatformSuperAdmin() || isPlatformAdmin();
    return NAV_CATEGORIES.filter((cat) => {
      if (cat.platformOnly && !platform) return false;
      return matchPermission(hasPermission, cat.permission);
    });
  }, [hasPermission, isPlatformSuperAdmin, isPlatformAdmin]);

  const activeCategory = getCategoryByPath(location.pathname);
  const onHub = isCategoryHubPath(location.pathname);
  const sidebarCollapsed = Boolean(
    activeCategory && activeCategory.items.length > 0 && !onHub && location.pathname !== '/dashboard',
  );

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  const handleCategoryClick = (href: string) => {
    if ((href === '/nouvelle-pesee' || href === '/operations/nouvelle') && clearWeighing) {
      clearWeighing();
    }
    setSidebarOpen(false);
  };

  const isCategoryActive = (catId: string, href: string) => {
    if (location.pathname === href) return true;
    return activeCategory?.id === catId && location.pathname !== '/dashboard';
  };

  const getNotificationIcon = (type: string) => {
    switch (type) {
      case 'weighing_started':
        return 'fas fa-play text-signal-teal';
      case 'weighing_completed':
        return 'fas fa-check text-brand-green';
      case 'weighing_rejected':
        return 'fas fa-times text-red-500';
      case 'weekly_summary':
        return 'fas fa-chart-bar text-brand-purple';
      case 'stock_low':
        return 'fas fa-exclamation-triangle text-accent-amber';
      case 'system_alert':
        return 'fas fa-bell text-signal-teal';
      default:
        return 'fas fa-bell text-app-muted';
    }
  };

  const formatTimeAgo = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffInMinutes = Math.floor((now.getTime() - date.getTime()) / (1000 * 60));

    if (diffInMinutes < 1) return "À l'instant";
    if (diffInMinutes < 60) return `Il y a ${diffInMinutes} min`;

    const diffInHours = Math.floor(diffInMinutes / 60);
    if (diffInHours < 24) return `Il y a ${diffInHours}h`;

    const diffInDays = Math.floor(diffInHours / 24);
    return `Il y a ${diffInDays}j`;
  };

  const pageTitle =
    location.pathname === '/dashboard'
      ? 'Tableau de bord'
      : activeCategory?.label || 'PESACORE';

  return (
    <div className="h-full flex flex-col bg-app-bg font-sans">
      <header className="sticky top-0 z-50 bg-white/95 backdrop-blur border-b border-app-line">
        <div className="flex justify-between items-center h-16 px-4 sm:px-6 gap-3">
          <div className="flex items-center gap-3 min-w-0">
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="lg:hidden p-2 rounded-md bg-white border border-app-line text-app-muted hover:text-core-navy"
              aria-label={sidebarOpen ? 'Fermer le menu' : 'Ouvrir le menu'}
            >
              <Bars3Icon className="h-5 w-5" />
            </button>
            <Link to="/dashboard" className="flex items-center gap-3 min-w-0">
              <div className="w-11 h-11 rounded-md overflow-hidden border border-core-navy/10 bg-white shadow-sm shrink-0">
                <img
                  src="/images/logo-pesacore-icon.png"
                  alt="PESACORE"
                  className="w-full h-full object-contain p-1"
                  onError={(e) => {
                    const img = e.currentTarget;
                    if (img.dataset.fallbackApplied === '1') return;
                    img.dataset.fallbackApplied = '1';
                    img.src = '/images/logo-pesacore-icon-sf.png';
                  }}
                />
              </div>
              <div className="hidden sm:flex flex-col min-w-0">
                <div className="text-sm font-bold tracking-wide leading-none">
                  <span className="text-core-navy">PESA</span>
                  <span className="text-signal-teal">CORE</span>
                </div>
                <span className="text-xs text-app-muted mt-1 truncate">{pageTitle}</span>
              </div>
            </Link>
          </div>

          <div className="hidden md:flex items-center gap-2 flex-1 max-w-md ml-auto">
            <div className="flex items-center gap-2 w-full bg-white border border-app-line rounded-md px-3 py-2 text-sm text-app-muted shadow-card">
              <MagnifyingGlassIcon className="h-4 w-4 shrink-0" />
              <input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Rechercher…"
                className="w-full bg-transparent outline-none text-core-navy placeholder:text-app-muted"
              />
            </div>
          </div>

          <div className="flex items-center gap-2 sm:gap-3">
            <ConnectionStatusBadge className="hidden sm:flex" />
            <ActiveCampaignBadge />

            {pendingChanges > 0 && (
              <Link
                to="/offline-management"
                className="hidden sm:inline-flex items-center gap-1.5 text-xs font-medium text-amber-700 bg-amber-50 border border-amber-200 px-2.5 py-1.5 rounded-md hover:bg-amber-100"
                title="Modifications hors ligne en attente"
              >
                <WifiIcon className="h-4 w-4" />
                Hors ligne ({pendingChanges})
              </Link>
            )}

            <div className="relative">
              <button
                onClick={() => setNotificationsOpen(!notificationsOpen)}
                className="w-10 h-10 rounded-md bg-white border border-app-line shadow-card flex items-center justify-center text-app-muted hover:text-core-navy relative"
              >
                <BellIcon className="h-5 w-5" />
                {unreadCount > 0 && (
                  <span className="absolute -top-1 -right-1 bg-red-500 text-white text-[10px] rounded-full h-5 w-5 flex items-center justify-center">
                    {unreadCount > 99 ? '99+' : unreadCount}
                  </span>
                )}
              </button>

              {notificationsOpen && (
                <div className="absolute right-0 mt-2 w-80 bg-white rounded-md shadow-lift border border-app-line z-[60] max-h-96 overflow-y-auto">
                  <div className="p-4">
                    <div className="flex items-center justify-between mb-3">
                      <h3 className="font-medium text-core-navy">Notifications</h3>
                      {unreadCount > 0 && (
                        <button
                          onClick={markAllAsRead}
                          className="text-xs text-signal-teal hover:underline"
                        >
                          Tout marquer comme lu
                        </button>
                      )}
                    </div>

                    {notifications.length === 0 ? (
                      <div className="text-center py-8 text-app-muted">
                        <BellIcon className="h-8 w-8 mx-auto mb-2 text-app-line" />
                        <p className="text-sm">Aucune notification</p>
                      </div>
                    ) : (
                      <div className="space-y-2">
                        {notifications.slice(0, 10).map((notification) => (
                          <div
                            key={notification.id}
                            className={`flex items-start gap-3 p-2 rounded-md cursor-pointer hover:bg-app-bg ${
                              !notification.read ? 'bg-signal-teal-soft' : ''
                            }`}
                            onClick={() => !notification.read && markAsRead(notification.id)}
                          >
                            <div
                              className={`w-2 h-2 rounded-full mt-2 ${
                                notification.read ? 'bg-gray-300' : 'bg-signal-teal'
                              }`}
                            />
                            <div className="flex-1 min-w-0">
                              <div className="flex items-center gap-2">
                                <i className={`${getNotificationIcon(notification.type)} text-sm`} />
                                <p className="text-sm font-medium text-core-navy truncate">
                                  {notification.title}
                                </p>
                              </div>
                              <p className="text-xs text-app-muted mt-1 line-clamp-2">
                                {notification.message}
                              </p>
                              <p className="text-xs text-app-muted mt-1">
                                {formatTimeAgo(notification.created_at)}
                              </p>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}

                    <div className="mt-4 pt-3 border-t border-app-line">
                      <button
                        onClick={() => {
                          setNotificationsOpen(false);
                          setNotificationsListOpen(true);
                        }}
                        className="w-full text-sm text-signal-teal hover:underline"
                      >
                        Voir toutes les notifications
                      </button>
                    </div>
                  </div>
                </div>
              )}
            </div>

            <div className="relative">
              <button
                onClick={() => setUserMenuOpen(!userMenuOpen)}
                className="flex items-center gap-2 p-1 rounded-md hover:bg-white border border-transparent hover:border-app-line transition-colors"
                aria-label="Menu utilisateur"
              >
                <div className="w-10 h-10 bg-signal-teal rounded-md flex items-center justify-center shadow-card">
                  <span className="text-white text-sm font-medium">
                    {user?.full_name?.split(' ').map((n) => n[0]).join('') || 'U'}
                  </span>
                </div>
                <ChevronDownIcon className="h-4 w-4 text-app-muted hidden sm:block" />
              </button>

              {userMenuOpen && (
                <div className="absolute right-0 mt-2 w-64 bg-white rounded-md shadow-lift border border-app-line z-[60]">
                  <div className="p-4 border-b border-app-line">
                    <p className="font-medium text-core-navy">{user?.full_name || 'Utilisateur'}</p>
                    <p className="text-sm text-app-muted">{user?.email || 'email@example.com'}</p>
                    <p className="text-xs text-app-muted mt-1">
                      {user?.role?.name || 'Rôle'} · {user?.default_site || 'Site'}
                    </p>
                  </div>
                  <div className="p-2">
                    <Link
                      to="/settings"
                      className="block px-3 py-2 text-sm text-core-navy hover:bg-app-bg rounded-md"
                    >
                      Paramètres
                    </Link>
                    <Link
                      to="/change-password"
                      className="block px-3 py-2 text-sm text-core-navy hover:bg-app-bg rounded-md"
                    >
                      Changer mot de passe
                    </Link>
                    <Link
                      to="/active-sessions"
                      className="block px-3 py-2 text-sm text-core-navy hover:bg-app-bg rounded-md"
                    >
                      Sessions actives
                    </Link>
                    <hr className="my-2 border-app-line" />
                    <button
                      onClick={handleLogout}
                      className="block w-full text-left px-3 py-2 text-sm text-red-600 hover:bg-red-50 rounded-md"
                    >
                      Déconnexion
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>

        <div className="bg-app-sidebar/80 border-b border-app-line px-4 sm:px-6 py-2">
          <div className="flex justify-between items-center">
            <div className="hidden lg:block">
              <TenantSiteInfo showLabels={true} />
            </div>
            <div className="lg:hidden">
              <TenantSiteInfo compact={true} />
            </div>
            <div className="lg:hidden">
              <SiteSelector />
            </div>
          </div>
        </div>
      </header>

      <div className="flex flex-1 min-h-0">
        <aside
          className={`${sidebarOpen ? 'translate-x-0' : '-translate-x-full'} lg:translate-x-0 fixed lg:static inset-y-0 left-0 z-40 ${
            sidebarCollapsed ? 'lg:w-[72px]' : 'w-[250px]'
          } w-[250px] bg-app-sidebar border-r border-app-line transform transition-all duration-300 ease-in-out lg:z-auto`}
        >
          <div className="h-full flex flex-col pt-16 lg:pt-0">
            <div className={`px-3 pt-3 ${sidebarCollapsed ? 'lg:px-2' : ''}`}>
              <p
                className={`text-[10px] tracking-[0.08em] uppercase text-app-muted mb-2 px-2 ${
                  sidebarCollapsed ? 'lg:hidden' : ''
                }`}
              >
                Menu principal
              </p>
            </div>

            <div className="flex-1 px-2 space-y-1 overflow-y-auto pb-3">
              {primaryNav.map((cat) => {
                const active = isCategoryActive(cat.id, cat.href);
                return (
                  <Link
                    key={cat.id}
                    to={cat.href}
                    onClick={() => handleCategoryClick(cat.href)}
                    title={cat.label}
                    className={`nav-item flex items-center gap-2.5 px-3 py-2.5 text-[13px] ${
                      sidebarCollapsed ? 'justify-center lg:px-2' : ''
                    } ${
                      active
                        ? 'active-nav text-core-navy'
                        : 'text-[#5B6575] hover:text-core-navy'
                    }`}
                  >
                    <cat.icon
                      className={`h-4 w-4 shrink-0 ${active ? 'text-signal-teal' : 'text-[#7A8698]'}`}
                    />
                    <span className={`truncate ${sidebarCollapsed ? 'lg:hidden' : ''}`}>
                      {cat.label}
                    </span>
                  </Link>
                );
              })}
            </div>

            <div className="p-3 border-t border-app-line space-y-1">
              <p
                className={`text-[10px] tracking-[0.08em] uppercase text-app-muted mb-2 px-1 ${
                  sidebarCollapsed ? 'lg:hidden' : ''
                }`}
              >
                Compte
              </p>
              <Link
                to="/change-password"
                className={`flex items-center gap-2.5 px-3 py-2.5 rounded-md hover:bg-white text-[#5B6575] text-[13px] ${
                  sidebarCollapsed ? 'justify-center lg:px-2' : ''
                }`}
              >
                <KeyIcon className="h-4 w-4 shrink-0" />
                <span className={sidebarCollapsed ? 'lg:hidden' : ''}>Mot de passe</span>
              </Link>
              <button
                onClick={handleLogout}
                className={`w-full flex items-center gap-2.5 px-3 py-2.5 rounded-md hover:bg-red-50 text-red-600 text-[13px] font-medium ${
                  sidebarCollapsed ? 'justify-center lg:px-2' : ''
                }`}
              >
                <ArrowRightOnRectangleIcon className="h-4 w-4 shrink-0" />
                <span className={sidebarCollapsed ? 'lg:hidden' : ''}>Déconnexion</span>
              </button>
            </div>
          </div>
        </aside>

        <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
          <div className="flex-1 overflow-y-auto flex flex-col">
            <FunctionalWorkspace>{children}</FunctionalWorkspace>
          </div>
        </div>
      </div>

      {sidebarOpen && (
        <div
          className="fixed inset-0 z-30 bg-black/40 lg:hidden"
          onClick={() => setSidebarOpen(false)}
          aria-hidden="true"
        />
      )}

      {(userMenuOpen || notificationsOpen) && (
        <div
          className="fixed inset-0 z-40"
          onClick={() => {
            setUserMenuOpen(false);
            setNotificationsOpen(false);
          }}
          aria-hidden="true"
        />
      )}

      <NotificationsList
        isOpen={notificationsListOpen}
        onClose={() => setNotificationsListOpen(false)}
      />

      <Footer />
    </div>
  );
};

export default Layout;
