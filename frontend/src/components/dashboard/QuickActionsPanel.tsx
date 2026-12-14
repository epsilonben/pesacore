import { Link } from 'react-router-dom';
import { BeakerIcon, BoltIcon, CubeIcon, PlusIcon } from '@heroicons/react/24/outline';
import PermissionGuard from '@/components/permissions/PermissionGuard';
import { PERMISSIONS } from '@/types/permissions';

type Props = {
  onNewWeighing: () => void;
};

export function QuickActionsPanel({ onNewWeighing }: Props) {
  return (
    <article className="dash-card">
      <div className="flex items-center gap-2.5">
        <div className="w-[34px] h-[34px] rounded-md bg-signal-teal-soft flex items-center justify-center">
          <BoltIcon className="h-4 w-4 text-signal-teal" />
        </div>
        <b className="text-sm text-core-navy">Actions</b>
      </div>

      <div className="mt-3 space-y-2">
        <PermissionGuard permission={PERMISSIONS.WEIGHING_CREATE}>
          <Link
            to="/nouvelle-pesee"
            onClick={onNewWeighing}
            className="w-full inline-flex items-center justify-center gap-2 rounded-md bg-signal-teal hover:bg-signal-teal-dark text-white text-xs font-semibold py-2.5 transition"
          >
            <PlusIcon className="h-4 w-4" />
            Nouvelle pesée
          </Link>
        </PermissionGuard>
        <PermissionGuard permission={PERMISSIONS.STOCK_VIEW}>
          <Link
            to="/stocks"
            className="w-full inline-flex items-center justify-center gap-2 rounded-md border border-app-line bg-white hover:bg-app-bg text-core-navy text-xs font-semibold py-2.5 transition"
          >
            <CubeIcon className="h-4 w-4 text-signal-teal" />
            Consulter stocks
          </Link>
        </PermissionGuard>
        <PermissionGuard permission={PERMISSIONS.QUALITY_ANALYSIS_VIEW}>
          <Link
            to="/quality-analysis"
            className="w-full inline-flex items-center justify-center gap-2 rounded-md border border-app-line bg-white hover:bg-app-bg text-core-navy text-xs font-semibold py-2.5 transition"
          >
            <BeakerIcon className="h-4 w-4 text-signal-teal" />
            Analyse qualité
          </Link>
        </PermissionGuard>
      </div>
    </article>
  );
}
