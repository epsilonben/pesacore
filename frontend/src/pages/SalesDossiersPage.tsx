import React, { useCallback, useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { PlusIcon } from '@heroicons/react/24/outline';
import lotService, { SalesDossier } from '@/services/lotService';
import {
  PageShell,
  ErrorBanner,
  StatutBadge,
  btnPrimary,
  btnSecondary,
  selectClass,
  cardClass,
  tableWrapClass,
  thClass,
  tdClass,
  formatKg,
} from '@/components/traceability/TraceabilityUi';

const SalesDossiersPage: React.FC = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [rows, setRows] = useState<SalesDossier[]>([]);
  const [detail, setDetail] = useState<SalesDossier | null>(null);
  const [error, setError] = useState('');
  const [typeOp, setTypeOp] = useState<'VENTE' | 'EXPORTATION'>('VENTE');
  const [loading, setLoading] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const data = await lotService.listDossiers();
      const list = data?.results || data?.data || data || [];
      setRows(Array.isArray(list) ? list : []);
    } catch (e: any) {
      setError(e?.message || 'Erreur');
    } finally {
      setLoading(false);
    }
  }, []);

  const loadDetail = useCallback(async (dossierId: string) => {
    setLoading(true);
    setError('');
    try {
      setDetail(await lotService.getDossier(dossierId));
    } catch (e: any) {
      setError(e?.message || 'Dossier introuvable');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (id) loadDetail(id);
    else load();
  }, [id, load, loadDetail]);

  const create = async () => {
    setError('');
    try {
      const d = await lotService.createDossier({ type_operation: typeOp });
      navigate(`/commerce/ventes/${d.id}`);
    } catch (e: any) {
      setError(e?.message || 'Création impossible');
    }
  };

  if (id && detail) {
    return (
      <PageShell
        title={detail.numero}
        description={`${detail.type_operation} · ${detail.client_nom || 'Sans client'}`}
        backTo="/commerce/ventes"
        backLabel="Dossiers"
        actions={<StatutBadge statut={detail.statut} />}
      >
        {error && <ErrorBanner message={error} onDismiss={() => setError('')} />}

        <p className="text-sm text-slate-600">
          Montant net :{' '}
          <span className="font-semibold text-core-navy">
            {Number(detail.montant_net || 0).toLocaleString('fr-FR')} {detail.devise || 'XOF'}
          </span>
        </p>

        <div className="flex flex-wrap gap-2">
          {detail.statut === 'BROUILLON' && (
            <button
              type="button"
              className={btnPrimary}
              onClick={async () => {
                await lotService.dossierAction(detail.id, 'valider');
                loadDetail(detail.id);
              }}
            >
              Valider
            </button>
          )}
          {['VALIDE', 'EN_COURS', 'PARTIEL'].includes(detail.statut) && (
            <button
              type="button"
              className="inline-flex items-center rounded-lg bg-core-navy px-4 py-2.5 text-sm font-medium text-white hover:opacity-90"
              onClick={async () => {
                await lotService.dossierAction(detail.id, 'confirmer');
                loadDetail(detail.id);
              }}
            >
              Confirmer et facturer
            </button>
          )}
          {!['CONFIRME', 'ANNULE'].includes(detail.statut) && (
            <button
              type="button"
              className={btnSecondary}
              onClick={async () => {
                await lotService.dossierAction(detail.id, 'annuler');
                loadDetail(detail.id);
              }}
            >
              Annuler
            </button>
          )}
        </div>

        <div className={cardClass}>
          <h2 className="text-sm font-semibold text-core-navy mb-3">Lignes</h2>
          <ul className="text-sm space-y-2">
            {(detail.lignes || []).map((l) => (
              <li key={l.id} className="flex justify-between gap-2 border-b border-slate-100 py-2">
                <span>
                  {l.lot_code || l.lot} @ {l.magasin_nom || l.magasin} — {formatKg(l.quantite_kg)}
                </span>
                <span className="font-medium text-core-navy">{l.montant_ligne}</span>
              </li>
            ))}
            {!detail.lignes?.length && (
              <li className="text-slate-500">Aucune ligne (API add-line)</li>
            )}
          </ul>
        </div>

        {!!detail.etapes?.length && (
          <div className={cardClass}>
            <h2 className="text-sm font-semibold text-core-navy mb-3">Étapes export</h2>
            <ul className="text-sm space-y-2">
              {detail.etapes.map((s) => (
                <li key={s.id} className="flex justify-between gap-3 items-center py-2 border-b border-slate-100">
                  <span>
                    <span className="text-slate-500">{s.ordre}.</span> {s.nom}{' '}
                    <StatutBadge statut={s.statut} />
                  </span>
                  {s.statut !== 'COMPLETED' && (
                    <button
                      type="button"
                      className="text-signal-teal text-xs font-medium hover:underline"
                      onClick={async () => {
                        await lotService.completeSalesStep(detail.id, s.id);
                        loadDetail(detail.id);
                      }}
                    >
                      Marquer fait
                    </button>
                  )}
                </li>
              ))}
            </ul>
          </div>
        )}

        {!!detail.factures?.length && (
          <div className={cardClass}>
            <h2 className="text-sm font-semibold text-core-navy mb-3">Factures</h2>
            <ul className="text-sm space-y-1">
              {detail.factures.map((f) => (
                <li key={f.id}>
                  {f.numero} — {f.montant_ttc} {detail.devise || 'XOF'}
                </li>
              ))}
            </ul>
          </div>
        )}
      </PageShell>
    );
  }

  return (
    <PageShell
      title="Ventes et exportations"
      description="Dossiers commerciaux multi-lots"
      actions={
        <>
          <select
            value={typeOp}
            onChange={(e) => setTypeOp(e.target.value as 'VENTE' | 'EXPORTATION')}
            className={`${selectClass} max-w-[180px]`}
          >
            <option value="VENTE">Vente</option>
            <option value="EXPORTATION">Exportation</option>
          </select>
          <button type="button" onClick={create} className={btnPrimary}>
            <PlusIcon className="h-5 w-5" />
            Nouveau dossier
          </button>
        </>
      }
    >
      {error && <ErrorBanner message={error} onDismiss={() => setError('')} />}

      {loading ? (
        <p className="text-sm text-slate-500 py-8 text-center">Chargement…</p>
      ) : (
        <div className={tableWrapClass}>
          <table className="min-w-full">
            <thead>
              <tr>
                <th className={thClass}>N° dossier</th>
                <th className={thClass}>Type</th>
                <th className={thClass}>Statut</th>
                <th className={thClass}>Montant net</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((d) => (
                <tr
                  key={d.id}
                  className="hover:bg-slate-50/80 cursor-pointer"
                  onClick={() => navigate(`/commerce/ventes/${d.id}`)}
                >
                  <td className={`${tdClass} font-medium text-signal-teal`}>{d.numero}</td>
                  <td className={tdClass}>{d.type_operation}</td>
                  <td className={tdClass}>
                    <StatutBadge statut={d.statut} />
                  </td>
                  <td className={tdClass}>
                    {Number(d.montant_net || 0).toLocaleString('fr-FR')} {d.devise || 'XOF'}
                  </td>
                </tr>
              ))}
              {!rows.length && (
                <tr>
                  <td colSpan={4} className={`${tdClass} text-center text-slate-500 py-8`}>
                    Aucun dossier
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

export default SalesDossiersPage;