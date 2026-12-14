import React, { useEffect, useState } from 'react';
import lotService from '@/services/lotService';
import {
  PageShell,
  ErrorBanner,
  cardClass,
} from '@/components/traceability/TraceabilityUi';

const TraceabilityDashboardPage: React.FC = () => {
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    lotService
      .dashboard()
      .then(setData)
      .catch((e) => setError(e?.message || 'Erreur'))
      .finally(() => setLoading(false));
  }, []);

  return (
    <PageShell
      title="Pilotage traçabilité"
      description="Lots, stocks lot, transferts et dossiers commerciaux"
    >
      {error && <ErrorBanner message={error} onDismiss={() => setError('')} />}

      {loading ? (
        <p className="text-sm text-slate-500 py-8 text-center">Chargement…</p>
      ) : data ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <KpiCard
            label="Lots"
            value={String(data.lots?.total ?? 0)}
            hint={`Dispo ${data.lots?.quantite_disponible_kg ?? 0} kg`}
          />
          <KpiCard
            label="Stock lot"
            value={`${data.stocks_lot?.disponible_kg ?? 0} kg`}
            hint={`Rés. ${data.stocks_lot?.reserve_kg ?? 0} · Transit ${data.stocks_lot?.transit_kg ?? 0}`}
          />
          <KpiCard
            label="Transferts"
            value={String(data.transferts?.total ?? 0)}
            hint={`En cours ${data.transferts?.en_cours ?? 0}`}
          />
          <KpiCard
            label="Dossiers ouverts"
            value={String(data.dossiers?.ouverts ?? 0)}
            hint={`Confirmés ${data.dossiers?.montant_net ?? 0} XOF`}
          />
        </div>
      ) : null}
    </PageShell>
  );
};

function KpiCard({ label, value, hint }: { label: string; value: string; hint?: string }) {
  return (
    <div className={cardClass}>
      <div className="text-xs uppercase tracking-wide text-slate-500">{label}</div>
      <div className="text-2xl font-semibold text-core-navy mt-1">{value}</div>
      {hint && <div className="text-xs text-slate-500 mt-1">{hint}</div>}
    </div>
  );
}

export default TraceabilityDashboardPage;