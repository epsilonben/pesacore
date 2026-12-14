import { ExclamationTriangleIcon } from '@heroicons/react/24/outline';

type AlertsProps = {
  completedToday: number;
  inProgress: number;
  rejectedToday: number;
  stockTons: number;
};

export function AlertsPanel({
  completedToday,
  inProgress,
  rejectedToday,
  stockTons,
}: AlertsProps) {
  const rejectRate =
    completedToday + rejectedToday > 0
      ? Math.round((rejectedToday / Math.max(completedToday + rejectedToday, 1)) * 100)
      : 0;

  return (
    <article className="dash-card">
      <div className="flex items-center gap-2.5">
        <div className="w-[34px] h-[34px] rounded-md bg-[#EEF2FF] flex items-center justify-center">
          <ExclamationTriangleIcon className="h-4 w-4 text-brand-purple" />
        </div>
        <b className="text-sm text-core-navy">Alertes</b>
      </div>

      <div className="mt-3 space-y-3">
        <div>
          <div className="flex items-center text-xs font-semibold text-core-navy">
            <span className="w-3.5 h-3.5 rounded-[4px] bg-signal-teal mr-2" />
            Stock net suivi
            <span className="ml-auto">{stockTons.toLocaleString('fr-FR')} t</span>
          </div>
          <div className="h-2 rounded-md bg-app-bg mt-2 overflow-hidden">
            <i
              className="block h-full rounded-md bg-signal-teal"
              style={{ width: `${Math.min(100, Math.max(8, stockTons ? 62 : 8))}%` }}
            />
          </div>
          <div className="flex justify-between text-[11px] text-app-muted mt-1">
            <span>Disponibilité</span>
            <span>Suivi temps réel</span>
          </div>
        </div>

        <div>
          <div className="flex items-center text-xs font-semibold text-core-navy">
            <span className="w-3.5 h-3.5 rounded-[4px] bg-accent-amber mr-2" />
            Refoulements
            <span className="ml-auto text-accent-amber">{rejectRate}%</span>
          </div>
          <div className="h-2 rounded-md bg-app-bg mt-2 overflow-hidden">
            <i
              className="block h-full rounded-md bg-accent-amber"
              style={{ width: `${Math.min(100, Math.max(4, rejectRate))}%` }}
            />
          </div>
          <div className="flex justify-between text-[11px] text-app-muted mt-1">
            <span>{rejectedToday} aujourd&apos;hui</span>
            <span>{inProgress} en cours</span>
          </div>
        </div>

        <div className="rounded-md border border-app-line bg-app-bg/60 px-3 py-2 text-[11px] text-app-muted">
          {completedToday} pesée{completedToday > 1 ? 's' : ''} complétée
          {completedToday > 1 ? 's' : ''} aujourd&apos;hui
        </div>
      </div>
    </article>
  );
}
