import React, { useMemo } from 'react';
import { useParams, Navigate } from 'react-router-dom';
import { Caravan, Store, UserCheck, Package } from 'lucide-react';
import {
  TruckIcon,
  UserGroupIcon,
  UserIcon,
  BuildingOfficeIcon,
  GlobeAltIcon,
  CubeIcon,
} from '@heroicons/react/24/outline';
import VehicleManagement from '@/components/administration/VehicleManagement';
import TrailerManagement from '@/components/administration/TrailerManagement';
import CarrierManagement from '@/components/administration/CarrierManagement';
import DriverManagement from '@/components/administration/DriverManagement';
import ClientManagement from '@/components/administration/ClientManagement';
import SupplierManagement from '@/components/administration/SupplierManagement';
import ExporterManagement from '@/components/administration/ExporterManagement';
import ProductManagement from '@/components/administration/ProductManagement';
import PackagingManagement from '@/components/administration/PackagingManagement';
import StoreManagement from '@/components/administration/StoreManagement';
import ConvoyeurManagement from '@/components/administration/ConvoyeurManagement';
import { REFERENTIEL_TAB_BY_SLUG } from '@/navigation/navConfig';

const TABS = [
  { slug: 'vehicules', name: 'Véhicules', description: 'Gestion des camions et véhicules', icon: TruckIcon, component: VehicleManagement },
  { slug: 'remorques', name: 'Remorques', description: 'Gestion des remorques', icon: Caravan, component: TrailerManagement },
  { slug: 'transporteurs', name: 'Transporteurs', description: 'Gestion des entreprises de transport', icon: UserGroupIcon, component: CarrierManagement },
  { slug: 'chauffeurs', name: 'Chauffeurs', description: 'Gestion des chauffeurs', icon: UserIcon, component: DriverManagement },
  { slug: 'convoyeurs', name: 'Convoyeurs', description: 'Gestion des convoyeurs', icon: UserCheck, component: ConvoyeurManagement },
  { slug: 'magasins', name: 'Magasins', description: 'Gestion des magasins et dépôts', icon: Store, component: StoreManagement },
  { slug: 'clients', name: 'Clients', description: 'Gestion des clients', icon: BuildingOfficeIcon, component: ClientManagement },
  { slug: 'fournisseurs', name: 'Fournisseurs', description: 'Gestion des fournisseurs', icon: BuildingOfficeIcon, component: SupplierManagement },
  { slug: 'exportateurs', name: 'Exportateurs', description: 'Gestion des exportateurs', icon: GlobeAltIcon, component: ExporterManagement },
  { slug: 'produits', name: 'Produits', description: 'Gestion des produits', icon: CubeIcon, component: ProductManagement },
  { slug: 'conditionnements', name: 'Conditionnements', description: "Gestion des emballages", icon: Package, component: PackagingManagement },
];

const ReferentielsDetailPage: React.FC = () => {
  const { slug } = useParams<{ slug: string }>();
  const tab = useMemo(() => TABS.find((t) => t.slug === slug), [slug]);

  if (!slug || !(slug in REFERENTIEL_TAB_BY_SLUG) || !tab) {
    return <Navigate to="/referentiels" replace />;
  }

  const Component = tab.component;

  return (
    <div className="p-4 md:p-6">
      <div className="mb-4 flex items-center gap-3">
        <div className="w-10 h-10 rounded-lg bg-teal-50 flex items-center justify-center">
          <tab.icon className="h-5 w-5 text-signal-teal" />
        </div>
        <div>
          <h1 className="text-xl font-semibold text-core-navy">{tab.name}</h1>
          <p className="text-sm text-gray-600">{tab.description}</p>
        </div>
      </div>
      <Component />
    </div>
  );
};

export default ReferentielsDetailPage;
