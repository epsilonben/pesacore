/**
 * Configuration centrale de la navigation PESACORE.
 * Organisée par processus métier.
 */
import type { ComponentType, SVGProps } from 'react';
import {
  HomeIcon,
  ClipboardDocumentListIcon,
  BookOpenIcon,
  ChartBarIcon,
  CogIcon,
  BuildingOffice2Icon,
  ScaleIcon,
  PlusIcon,
  ClockIcon,
  TicketIcon,
  BeakerIcon,
  ArchiveBoxIcon,
  ArrowsRightLeftIcon,
  TruckIcon,
  UsersIcon,
  ShieldCheckIcon,
  BuildingOfficeIcon,
  CubeIcon,
  UserGroupIcon,
  MapPinIcon,
  CurrencyDollarIcon,
  DocumentTextIcon,
  QueueListIcon,
  GlobeAltIcon,
  CalendarDaysIcon,
} from '@heroicons/react/24/outline';
import { PERMISSIONS, type PermissionCode } from '@/types/permissions';

export type HeroIcon = ComponentType<SVGProps<SVGSVGElement>>;

export type NavItemStatus = 'ready' | 'coming_soon';

export interface NavItem {
  id: string;
  label: string;
  description?: string;
  href: string;
  icon: HeroIcon;
  permission?: PermissionCode | PermissionCode[];
  status?: NavItemStatus;
  group?: string;
  highlight?: boolean;
}

export interface NavCategory {
  id: string;
  label: string;
  description: string;
  href: string;
  icon: HeroIcon;
  permission?: PermissionCode | PermissionCode[];
  platformOnly?: boolean;
  items: NavItem[];
}

export const NAV_CATEGORIES: NavCategory[] = [
  {
    id: 'dashboard',
    label: 'Tableau de bord',
    description: "Synthèse de l'activité du site",
    href: '/dashboard',
    icon: HomeIcon,
    permission: PERMISSIONS.WEIGHING_VIEW,
    items: [],
  },
  {
    id: 'operations',
    label: 'Opérations',
    description: 'Opérations, qualité, tickets et stocks au quotidien',
    href: '/operations',
    icon: ClipboardDocumentListIcon,
    permission: PERMISSIONS.WEIGHING_VIEW,
    items: [
      {
        id: 'nouvelle-operation',
        label: 'Nouvelle opération',
        description: 'Pesée simple ou parcours multi-étapes sur un lot',
        href: '/operations/nouvelle',
        icon: PlusIcon,
        permission: PERMISSIONS.WEIGHING_CREATE,
        group: 'Opérations',
        highlight: true,
      },
      {
        id: 'nouveau-lot',
        label: 'Nouveau lot',
        description: 'Ouvrir un lot (fiche identité, code automatique)',
        href: '/lots/nouveau',
        icon: PlusIcon,
        permission: PERMISSIONS.WEIGHING_CREATE,
        group: 'Opérations',
      },
      {
        id: 'pesees-en-cours',
        label: 'Pesées en cours',
        description: 'File des pesées à poursuivre, valider ou refuser',
        href: '/weighing',
        icon: QueueListIcon,
        permission: PERMISSIONS.WEIGHING_VIEW,
        group: 'Opérations',
      },
      {
        id: 'historique-pesees',
        label: 'Historique des pesées',
        description: 'Consulter et exporter les pesées passées',
        href: '/history',
        icon: ClockIcon,
        permission: PERMISSIONS.WEIGHING_VIEW,
        group: 'Opérations',
      },
      {
        id: 'tickets',
        label: 'Tickets',
        description: 'Tickets complétés : édition, impression, envoi',
        href: '/tickets',
        icon: TicketIcon,
        permission: PERMISSIONS.WEIGHING_VIEW,
        group: 'Opérations',
      },
      {
        id: 'analyse-qualite',
        label: 'Analyse qualité',
        description: "Pesées en attente de contrôle qualité",
        href: '/quality-analysis',
        icon: BeakerIcon,
        permission: PERMISSIONS.QUALITY_ANALYSIS_VIEW,
        group: 'Contrôle qualité',
      },
      {
        id: 'stocks',
        label: 'Gestion de stock',
        description: "Vue d'ensemble, entrepôts, mouvements et rapports",
        href: '/stock-management',
        icon: ArchiveBoxIcon,
        permission: PERMISSIONS.STOCK_VIEW,
        group: 'Stocks et mouvements',
      },
      {
        id: 'stocks-completion',
        label: 'Complétion stock',
        description: 'Mise en stock des pesées complètes',
        href: '/stocks',
        icon: CubeIcon,
        permission: PERMISSIONS.STOCK_VIEW,
        group: 'Stocks et mouvements',
      },
      {
        id: 'lots',
        label: 'Lots',
        description: 'Traçabilité, parcours et historique des lots',
        href: '/lots',
        icon: QueueListIcon,
        permission: PERMISSIONS.STOCK_VIEW,
        group: 'Stocks et mouvements',
      },
      {
        id: 'stocks-lot',
        label: 'Stocks par lot',
        description: 'Disponible, réservé et transit par lot × magasin',
        href: '/stocks-lot',
        icon: ArchiveBoxIcon,
        permission: PERMISSIONS.STOCK_VIEW,
        group: 'Stocks et mouvements',
      },
      {
        id: 'transferts',
        label: 'Transferts magasin',
        description: 'Transferts inter-magasins par lots',
        href: '/transferts',
        icon: ArrowsRightLeftIcon,
        permission: PERMISSIONS.STOCK_VIEW,
        group: 'Stocks et mouvements',
      },
      {
        id: 'reception',
        label: 'Réceptions',
        description: 'Suivi des arrivages et bons de réception',
        href: '/operations/reception',
        icon: TruckIcon,
        permission: PERMISSIONS.WEIGHING_VIEW,
        group: 'Réception et expédition',
        status: 'coming_soon',
      },
      {
        id: 'expedition',
        label: 'Expéditions',
        description: 'Préparation, chargement et sorties',
        href: '/operations/expedition',
        icon: ArrowsRightLeftIcon,
        permission: PERMISSIONS.WEIGHING_VIEW,
        group: 'Réception et expédition',
        status: 'coming_soon',
      },
    ],
  },
  {
    id: 'commerce',
    label: 'Commerce & Finance',
    description: 'Achats, ventes, facturation et règlements',
    href: '/commerce',
    icon: CurrencyDollarIcon,
    permission: PERMISSIONS.WEIGHING_VIEW,
    items: [
      {
        id: 'achats',
        label: 'Achats',
        description: 'Achats producteurs et coopératives',
        href: '/commerce/achats',
        icon: DocumentTextIcon,
        group: 'Flux commerciaux',
        status: 'coming_soon',
      },
      {
        id: 'ventes',
        label: 'Ventes & exportations',
        description: 'Dossiers multi-lots, tarifs et factures',
        href: '/commerce/ventes',
        icon: DocumentTextIcon,
        permission: PERMISSIONS.WEIGHING_VIEW,
        group: 'Flux commerciaux',
      },
      {
        id: 'facturation',
        label: 'Facturation & paiements',
        description: 'Factures, avoirs, acomptes et soldes',
        href: '/commerce/facturation',
        icon: CurrencyDollarIcon,
        group: 'Finance',
        status: 'coming_soon',
      },
      {
        id: 'rapprochements',
        label: 'Rapprochements',
        description: 'Pesées, stocks, factures et paiements',
        href: '/commerce/rapprochements',
        icon: ArrowsRightLeftIcon,
        group: 'Finance',
        status: 'coming_soon',
      },
    ],
  },
  {
    id: 'referentiels',
    label: 'Référentiels',
    description: 'Données de base des opérations',
    href: '/referentiels',
    icon: BookOpenIcon,
    permission: PERMISSIONS.USER_MANAGEMENT_VIEW,
    items: [
      {
        id: 'vehicules',
        label: 'Véhicules',
        description: 'Camions et véhicules',
        href: '/referentiels/vehicules',
        icon: TruckIcon,
        permission: PERMISSIONS.USER_MANAGEMENT_VIEW,
        group: 'Transport',
      },
      {
        id: 'remorques',
        label: 'Remorques',
        description: 'Remorques et attelages',
        href: '/referentiels/remorques',
        icon: TruckIcon,
        permission: PERMISSIONS.USER_MANAGEMENT_VIEW,
        group: 'Transport',
      },
      {
        id: 'transporteurs',
        label: 'Transporteurs',
        description: 'Entreprises de transport',
        href: '/referentiels/transporteurs',
        icon: BuildingOfficeIcon,
        permission: PERMISSIONS.USER_MANAGEMENT_VIEW,
        group: 'Transport',
      },
      {
        id: 'chauffeurs',
        label: 'Chauffeurs',
        description: 'Conducteurs',
        href: '/referentiels/chauffeurs',
        icon: UserGroupIcon,
        permission: PERMISSIONS.USER_MANAGEMENT_VIEW,
        group: 'Transport',
      },
      {
        id: 'convoyeurs',
        label: 'Convoyeurs',
        description: 'Accompagnateurs',
        href: '/referentiels/convoyeurs',
        icon: UsersIcon,
        permission: PERMISSIONS.USER_MANAGEMENT_VIEW,
        group: 'Transport',
      },
      {
        id: 'clients',
        label: 'Clients',
        description: 'Clients et partenaires',
        href: '/referentiels/clients',
        icon: BuildingOfficeIcon,
        permission: PERMISSIONS.USER_MANAGEMENT_VIEW,
        group: 'Partenaires',
      },
      {
        id: 'fournisseurs',
        label: 'Fournisseurs',
        description: 'Fournisseurs et producteurs',
        href: '/referentiels/fournisseurs',
        icon: BuildingOfficeIcon,
        permission: PERMISSIONS.USER_MANAGEMENT_VIEW,
        group: 'Partenaires',
      },
      {
        id: 'exportateurs',
        label: 'Exportateurs',
        description: 'Exportateurs',
        href: '/referentiels/exportateurs',
        icon: GlobeAltIcon,
        permission: PERMISSIONS.USER_MANAGEMENT_VIEW,
        group: 'Partenaires',
      },
      {
        id: 'produits',
        label: 'Produits',
        description: 'Produits et variétés',
        href: '/referentiels/produits',
        icon: CubeIcon,
        permission: PERMISSIONS.USER_MANAGEMENT_VIEW,
        group: 'Produits',
      },
      {
        id: 'conditionnements',
        label: 'Conditionnements',
        description: 'Sacs et conditionnements',
        href: '/referentiels/conditionnements',
        icon: ArchiveBoxIcon,
        permission: PERMISSIONS.USER_MANAGEMENT_VIEW,
        group: 'Produits',
      },
      {
        id: 'magasins-ref',
        label: 'Magasins',
        description: 'Magasins et dépôts (aussi dans Administration)',
        href: '/referentiels/magasins',
        icon: BuildingOfficeIcon,
        permission: [PERMISSIONS.STOCK_MANAGE_WAREHOUSES, PERMISSIONS.STOCK_VIEW, PERMISSIONS.USER_MANAGEMENT_VIEW],
        group: 'Sites & dépôts',
      },
    ],
  },
  {
    id: 'pilotage',
    label: 'Pilotage',
    description: 'Statistiques, indicateurs et rapports',
    href: '/pilotage',
    icon: ChartBarIcon,
    permission: PERMISSIONS.STATISTICS_VIEW,
    items: [
      {
        id: 'statistiques',
        label: 'Statistiques et rapports',
        description: 'Indicateurs de pesées, exports et analyses',
        href: '/statistics',
        icon: ChartBarIcon,
        permission: PERMISSIONS.STATISTICS_VIEW,
        group: 'Analyse',
      },
      {
        id: 'traceability-dashboard',
        label: 'Pilotage traçabilité',
        description: 'Lots, stocks lot, transferts et dossiers',
        href: '/pilotage/tracabilite',
        icon: QueueListIcon,
        permission: PERMISSIONS.STATISTICS_VIEW,
        group: 'Analyse',
      },
    ],
  },
  {
    id: 'administration',
    label: 'Administration',
    description: 'Entreprise, sites, utilisateurs et règles',
    href: '/administration',
    icon: CogIcon,
    permission: [PERMISSIONS.SETTINGS_VIEW, PERMISSIONS.USER_MANAGEMENT_VIEW, PERMISSIONS.SITE_MANAGEMENT_VIEW],
    items: [
      {
        id: 'parametres',
        label: 'Paramètres',
        description: 'Configuration générale, sécurité, notifications',
        href: '/settings',
        icon: CogIcon,
        permission: PERMISSIONS.SETTINGS_VIEW,
        group: 'Entreprise',
      },
      {
        id: 'campagnes',
        label: 'Campagnes',
        description: 'Saisons agricoles : ouverture, clôture et suivi des opérations',
        href: '/campagnes',
        icon: CalendarDaysIcon,
        permission: PERMISSIONS.SETTINGS_VIEW,
        group: 'Entreprise',
      },
      {
        id: 'weighing-paths',
        label: 'Parcours multi-étapes',
        description: 'Définition et publication des parcours lot',
        href: '/administration/parcours',
        icon: QueueListIcon,
        permission: PERMISSIONS.SETTINGS_VIEW,
        group: 'Entreprise',
      },
      {
        id: 'magasins',
        label: 'Magasins',
        description: 'Magasins et dépôts du site',
        href: '/referentiels/magasins',
        icon: BuildingOfficeIcon,
        permission: [PERMISSIONS.STOCK_MANAGE_WAREHOUSES, PERMISSIONS.STOCK_VIEW],
        group: 'Infrastructure',
      },
      {
        id: 'ponts-bascule',
        label: 'Ponts-bascules',
        description: 'Configuration des équipements de pesée',
        href: '/config/ponts-bascule',
        icon: ScaleIcon,
        permission: PERMISSIONS.SETTINGS_VIEW,
        group: 'Infrastructure',
      },
      {
        id: 'sites',
        label: 'Sites',
        description: 'Gestion et sélection des sites',
        href: '/multi-site',
        icon: MapPinIcon,
        permission: PERMISSIONS.SITE_MANAGEMENT_VIEW,
        group: 'Infrastructure',
      },
      {
        id: 'utilisateurs',
        label: 'Utilisateurs',
        description: 'Comptes et rôles opérationnels',
        href: '/users',
        icon: UsersIcon,
        permission: PERMISSIONS.USER_MANAGEMENT_VIEW,
        group: 'Accès',
      },
      {
        id: 'permissions',
        label: 'Permissions et rôles',
        description: "Droits d'accès de la plateforme",
        href: '/permission-management',
        icon: ShieldCheckIcon,
        permission: PERMISSIONS.PERMISSION_MANAGEMENT_VIEW,
        group: 'Accès',
      },
      {
        id: 'sessions',
        label: 'Sessions',
        description: 'Sessions actives et sécurité',
        href: '/active-sessions',
        icon: ShieldCheckIcon,
        permission: PERMISSIONS.USER_MANAGEMENT_VIEW,
        group: 'Accès',
      },
      {
        id: 'attribution-sites',
        label: 'Attribution utilisateurs / sites',
        description: 'Affecter les utilisateurs aux sites',
        href: '/multi-site?tab=assignment',
        icon: UserGroupIcon,
        permission: PERMISSIONS.USER_MANAGEMENT_CREATE,
        group: 'Accès',
      },
    ],
  },
  {
    id: 'saas',
    label: 'Console SaaS',
    description: 'Tenants, licences et pilotage éditeur',
    href: '/saas',
    icon: BuildingOffice2Icon,
    permission: PERMISSIONS.TENANT_MANAGEMENT_VIEW,
    platformOnly: true,
    items: [
      {
        id: 'tenants-overview',
        label: 'Multi-site & tenants',
        description: 'Vue consolidée sites et organisations',
        href: '/multi-site-tenant',
        icon: BuildingOffice2Icon,
        permission: PERMISSIONS.TENANT_MANAGEMENT_VIEW,
        group: 'Organisations',
      },
      {
        id: 'tenants',
        label: 'Gestion des tenants',
        description: 'Entreprises clientes',
        href: '/tenant-management',
        icon: BuildingOfficeIcon,
        permission: PERMISSIONS.TENANT_MANAGEMENT_CREATE,
        group: 'Organisations',
      },
      {
        id: 'abonnements',
        label: 'Abonnements & licences',
        description: 'Formules, quotas et facturation SaaS',
        href: '/saas/abonnements',
        icon: CurrencyDollarIcon,
        permission: PERMISSIONS.TENANT_MANAGEMENT_VIEW,
        group: 'Commercial éditeur',
        status: 'coming_soon',
      },
    ],
  },
];

export function matchPermission(
  hasPermission: (code: PermissionCode) => boolean,
  permission?: PermissionCode | PermissionCode[]
): boolean {
  if (!permission) return true;
  if (Array.isArray(permission)) return permission.some((p) => hasPermission(p));
  return hasPermission(permission);
}

export function getCategoryById(id: string): NavCategory | undefined {
  return NAV_CATEGORIES.find((c) => c.id === id);
}

export function getCategoryByPath(pathname: string): NavCategory | undefined {
  const path = pathname.split('?')[0];
  if (path === '/dashboard' || path === '/') return getCategoryById('dashboard');

  const hub = NAV_CATEGORIES.find((c) => c.href === path);
  if (hub) return hub;

  // Référentiels master-data
  if (path.startsWith('/referentiels')) return getCategoryById('referentiels');

  // Sous-routes administration (utilisateurs détail, create-user, etc.)
  if (path.startsWith('/administration/')) return getCategoryById('administration');

  let best: { cat: NavCategory; len: number } | null = null;
  for (const cat of NAV_CATEGORIES) {
    for (const item of cat.items) {
      const itemPath = item.href.split('?')[0];
      if (path === itemPath || path.startsWith(`${itemPath}/`)) {
        if (!best || itemPath.length > best.len) {
          best = { cat, len: itemPath.length };
        }
      }
    }
  }

  if (
    path === '/offline-management' ||
    path === '/quality' ||
    path === '/nouvelle-pesee' ||
    path.startsWith('/operations/')
  ) {
    return getCategoryById('operations');
  }

  // Ancienne page admin référentiels unique
  if (path === '/administration/master-data') {
    return getCategoryById('referentiels');
  }

  return best?.cat;
}

export function isCategoryHubPath(pathname: string): boolean {
  const path = pathname.split('?')[0];
  return NAV_CATEGORIES.some((c) => c.href === path && c.id !== 'dashboard');
}

export function getBreadcrumb(pathname: string): { label: string; href?: string }[] {
  const path = pathname.split('?')[0];
  const cat = getCategoryByPath(path);
  if (!cat) return [];

  const crumbs: { label: string; href?: string }[] = [{ label: cat.label, href: cat.href }];
  if (path === cat.href) return crumbs;

  const item = cat.items.find((i) => {
    const itemPath = i.href.split('?')[0];
    return path === itemPath || path.startsWith(`${itemPath}/`);
  });
  if (item) crumbs.push({ label: item.label });
  return crumbs;
}

export const REFERENTIEL_TAB_BY_SLUG: Record<string, number> = {
  vehicules: 0,
  remorques: 1,
  transporteurs: 2,
  chauffeurs: 3,
  convoyeurs: 4,
  magasins: 5,
  clients: 6,
  fournisseurs: 7,
  exportateurs: 8,
  produits: 9,
  conditionnements: 10,
};
