import React, { useEffect, useState } from 'react';
import lotService from '@/services/lotService';
import {
  PageShell,
  ErrorBanner,
  cardClass,
  tableWrapClass,
  thClass,
  tdClass,
  formatKg,
} from '@/components/traceability/TraceabilityUi';

const LotStockPage: React.FC = () => {
  const [summary, setSummary] = useState<any>(null);
  const [rows, setRows] = useState<any[]>([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    (async () => {
      setLoading(true);
      try {
        const [s, list] = await Promise.all([
          lotService.stockSummary(),
          lotService.listStockLots({ page_size: 100 }),
        ]);
        setSummary(s);
        const data = list?.results || list?.data || list || [];
        setRows(Array.isArray(data) ? data : []);
      } catch (e: any) {
        setError(e?.message || 'Erreur');
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  return (
    <PageShell
      title="Stocks par lot"
      description="Disponible, réservé et en transit — en complément du stock produit × magasin"
    >
      {error && <ErrorBanner message={error} onDismiss={() => setError('')} />}

      {summary && (
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <SummaryCard label="Disponible" value={formatKg(summary.total_dispo)} />
          <SummaryCard
            label="Magasins"
            value={String((summary.par_magasin || []).length)}
            sub="sites de stockage"
          />
          <SummaryCard
            label="Produits"
            value={String((summary.par_produit || []).length)}
            sub="références distinctes"
          />
        </div>
      )}

      {loading ? (
        <p className="text-sm text-slate-500 py-8 text-center">Chargement…</p>
      ) : (
        <div className={tableWrapClass}>
          <table className="min-w-full">
            <thead>
              <tr>
                <th className={thClass}>Lot</th>
                <th className={thClass}>Magasin</th>
                <th className={thClass}>Produit</th>
                <th className={thClass}>Dispo</th>
                <th className={thClass}>Réservé</th>
                <th className={thClass}>Transit</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.id} className="hover:bg-slate-50/80">
                  <td className={`${tdClass} font-medium text-core-navy`}>{r.lot_code || r.lot}</td>
                  <td className={tdClass}>{r.magasin_nom || r.magasin}</td>
                  <td className={tdClass}>{r.produit_nom || '—'}</td>
                  <td className={tdClass}>{formatKg(r.quantite_disponible_kg)}</td>
                  <td className={tdClass}>{formatKg(r.quantite_reservee_kg)}</td>
                  <td className={tdClass}>{formatKg(r.quantite_en_transit_kg)}</td>
                </tr>
              ))}
              {!rows.length && (
                <tr>
                  <td colSpan={6} className={`${tdClass} text-center text-slate-500 py-8`}>
                    Aucune ligne de stock lot
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      )}
    </PageShell>
  );
};

function SummaryCard({
  label,
  value,
  sub,
}: {
  label: string;
  value: string;
  sub?: string;
}) {
  return (
    <div className={cardClass}>
      <div className="text-xs uppercase tracking-wide text-slate-500">{label}</div>
      <div className="text-2xl font-semibold text-core-navy mt-1">{value}</div>
      {sub && <div className="text-xs text-slate-500 mt-0.5">{sub}</div>}
    </div>
  );
}

export default LotStockPage;