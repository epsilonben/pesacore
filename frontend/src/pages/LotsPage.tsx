import React, { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { MagnifyingGlassIcon, PlusIcon } from '@heroicons/react/24/outline';
import lotService, { Lot, WeighingPath } from '@/services/lotService';
import weighingService from '@/services/weighing';
import SearchableSelect from '@/components/SearchableSelect';
import PathRunRunner from '@/components/traceability/PathRunRunner';
import {
  PageShell,
  ErrorBanner,
  Field,
  StatutBadge,
  btnPrimary,
  inputClass,
  selectClass,
  cardClass,
  tableWrapClass,
  thClass,
  tdClass,
  formatKg,
} from '@/components/traceability/TraceabilityUi';
const LotsPage: React.FC = () => {
  const { id } = useParams();
  const [lots, setLots] = useState<Lot[]>([]);
  const [detail, setDetail] = useState<Lot | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [search, setSearch] = useState('');
  const [filterStatut, setFilterStatut] = useState('');
  const [magasinId, setMagasinId] = useState('');
  const [qty, setQty] = useState('');
  const [magasinOptions, setMagasinOptions] = useState<Array<{ value: string; label: string }>>([]);
  const [publishedPaths, setPublishedPaths] = useState<WeighingPath[]>([]);
  const [selectedPathId, setSelectedPathId] = useState('');

  useEffect(() => {
    (async () => {
      try {
        const res = await weighingService.getMagasins({ page_size: 500 });
        const list = res?.results || [];
        setMagasinOptions(
          list.map((m: { id: number; nom: string; adresse?: string }) => ({
            value: String(m.id),
            label: `${m.nom}${m.adresse ? ` — ${m.adresse}` : ''}`,
          }))
        );
      } catch {
        setMagasinOptions([]);
      }
    })();
  }, []);

  useEffect(() => {
    (async () => {
      try {
        const data = await lotService.listPaths({ page_size: 100 });
        const rows = data?.results || data?.data || data || [];
        const list = Array.isArray(rows) ? rows : [];
        setPublishedPaths(list.filter((p: WeighingPath) => p.latest_version?.is_published));
      } catch {
        setPublishedPaths([]);
      }
    })();
  }, []);

  const loadList = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const params: Record<string, unknown> = { page_size: 50 };
      if (search) params.search = search;
      if (filterStatut) params.statut = filterStatut;
      const data = await lotService.listLots(params);
      const rows = data?.results || data?.data || data || [];
      setLots(Array.isArray(rows) ? rows : []);
    } catch (e: any) {
      setError(e?.message || 'Erreur chargement lots');
    } finally {
      setLoading(false);
    }
  }, [search, filterStatut]);

  const loadDetail = useCallback(async (lotId: string) => {
    setLoading(true);
    setError('');
    try {
      setDetail(await lotService.getLot(lotId));
    } catch (e: any) {
      setError(e?.message || 'Lot introuvable');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (id) loadDetail(id);
    else loadList();
  }, [id, loadDetail, loadList]);

  const handleMiseEnMagasin = async () => {
    if (!detail || !magasinId || !qty) return;
    setError('');
    try {
      await lotService.miseEnMagasin(detail.id, [
        { magasin_id: Number(magasinId), quantite_kg: qty },
      ]);
      await loadDetail(detail.id);
      setMagasinId('');
      setQty('');
    } catch (e: any) {
      setError(e?.message || 'Mise en magasin échouée');
    }
  };

  const handleStartPath = async () => {
    if (!detail || !selectedPathId) return;
    setError('');
    try {
      await lotService.startPath(detail.id, selectedPathId);
      setSelectedPathId('');
      await loadDetail(detail.id);
    } catch (e: any) {
      setError(e?.response?.data?.message || e?.message || 'Démarrage du parcours impossible');
    }
  };

  if (id && detail) {
    const activeRun = (detail.path_runs || []).find((r) => r.statut === 'EN_COURS' || r.statut === 'BLOQUE');
    return (
      <PageShell
        title={detail.code}
        description={`${detail.produit_nom || 'Sans produit'} · ${detail.site_nom || ''} · ${detail.type_operation || 'RECEPTION'}`}
        backTo="/lots"
        backLabel="Lots"
        actions={<StatutBadge statut={detail.statut} />}
      >
        {error && <ErrorBanner message={error} onDismiss={() => setError('')} />}

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className={cardClass}>
            <h2 className="text-sm font-semibold text-core-navy mb-3">Quantités</h2>
            <dl className="grid grid-cols-2 gap-3 text-sm mb-4">
              <div>
                <dt className="text-slate-500">Disponible</dt>
                <dd className="font-medium text-core-navy">{formatKg(detail.quantite_disponible_kg)}</dd>
              </div>
              <div>
                <dt className="text-slate-500">Initiale</dt>
                <dd className="font-medium">{formatKg(detail.quantite_initiale_kg)}</dd>
              </div>
            </dl>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 items-end border-t border-slate-100 pt-4">
              <Field label="Magasin">
                <SearchableSelect
                  value={magasinId}
                  onChange={setMagasinId}
                  options={magasinOptions}
                  placeholder="Sélectionner un magasin"
                  className="w-full"
                />
              </Field>
              <Field label="Quantité (kg)">
                <input
                  type="number"
                  min={0}
                  step="0.01"
                  value={qty}
                  onChange={(e) => setQty(e.target.value)}
                  className={inputClass}
                  placeholder="0"
                />
              </Field>
              <button
                type="button"
                onClick={handleMiseEnMagasin}
                className={`${btnPrimary} sm:col-span-2`}
                disabled={!magasinId || !qty}
              >
                Mise en magasin
              </button>
            </div>
          </div>

          <div className={cardClass}>
            <h2 className="text-sm font-semibold text-core-navy mb-3">Stocks magasin</h2>
            <ul className="text-sm space-y-2">
              {(detail.stocks_magasin || []).map((s) => (
                <li key={s.id} className="flex justify-between gap-2 py-1 border-b border-slate-100">
                  <span className="text-slate-700">{s.magasin_nom || s.magasin}</span>
                  <span className="font-medium text-core-navy">{formatKg(s.quantite_disponible_kg)}</span>
                </li>
              ))}
              {!detail.stocks_magasin?.length && (
                <li className="text-slate-500 py-2">Aucun stock lot enregistré</li>
              )}
            </ul>
          </div>
        </div>

        <div className={cardClass}>
          <h2 className="text-sm font-semibold text-core-navy mb-3">Parcours multi-étapes</h2>
          {activeRun ? (
            <PathRunRunner
              run={activeRun}
              lotId={detail.id}
              onRefresh={() => loadDetail(detail.id)}
              onError={setError}
            />
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 items-end">
              <Field label="Parcours publié (même type d’opération)">
                <select
                  className={selectClass}
                  value={selectedPathId}
                  onChange={(e) => setSelectedPathId(e.target.value)}
                >
                  <option value="">Choisir un parcours…</option>
                  {publishedPaths
                    .filter(
                      (p) =>
                        (p.type_operation || 'RECEPTION') ===
                        (detail.type_operation || 'RECEPTION')
                    )
                    .map((p) => (
                      <option key={p.id} value={p.id}>
                        {p.code} — {p.nom} · {p.type_operation || 'RECEPTION'}
                      </option>
                    ))}
                </select>
              </Field>
              <button
                type="button"
                className={btnPrimary}
                disabled={!selectedPathId}
                onClick={handleStartPath}
              >
                Démarrer le parcours
              </button>
              {!publishedPaths.length && (
                <p className="sm:col-span-2 text-xs text-slate-500">
                  Aucun parcours publié. Créez et publiez un parcours dans Administration → Parcours.
                </p>
              )}
            </div>
          )}
        </div>

        <div className={cardClass}>
          <h2 className="text-sm font-semibold text-core-navy mb-3">Historique</h2>
          <ul className="text-sm space-y-3 border-l-2 border-slate-200 pl-4">
            {(detail.events || []).map((ev) => (
              <li key={ev.id}>
                <span className="font-medium text-slate-700">{ev.type_evenement}</span>
                <span className="text-slate-500"> — </span>
                <span className="text-slate-600">{ev.message}</span>
                <div className="text-xs text-slate-400 mt-0.5">
                  {new Date(ev.created_at).toLocaleString('fr-FR')}
                </div>
              </li>
            ))}
            {!detail.events?.length && <li className="text-slate-500">Aucun événement</li>}
          </ul>
        </div>
      </PageShell>
    );
  }

  return (
    <PageShell
      title="Lots"
      description="Liste et suivi des lots du site actif"
      actions={
        <Link to="/lots/nouveau" className={btnPrimary}>
          <PlusIcon className="h-5 w-5" />
          Nouveau lot
        </Link>
      }
    >
      {error && <ErrorBanner message={error} onDismiss={() => setError('')} />}

      <div className="flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <MagnifyingGlassIcon className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Rechercher par code ou provenance…"
            className={`${inputClass} pl-9`}
          />
        </div>
        <select
          value={filterStatut}
          onChange={(e) => setFilterStatut(e.target.value)}
          className={`${selectClass} sm:max-w-[200px]`}
        >
          <option value="">Tous les statuts</option>
          {Object.keys({
            OUVERT: 1,
            EN_STOCK: 1,
            EN_PARCOURS: 1,
            RESERVE: 1,
            CLOTURE: 1,
          }).map((s) => (
            <option key={s} value={s}>
              {s.replace(/_/g, ' ')}
            </option>
          ))}
        </select>
      </div>

      {loading ? (
        <p className="text-sm text-slate-500 py-8 text-center">Chargement…</p>
      ) : (
        <div className={tableWrapClass}>
          <table className="min-w-full">
            <thead>
              <tr>
                <th className={thClass}>Code</th>
                <th className={thClass}>Statut</th>
                <th className={thClass}>Produit</th>
                <th className={thClass}>Dispo</th>
              </tr>
            </thead>
            <tbody>
              {lots.map((lot) => (
                <tr key={lot.id} className="hover:bg-slate-50/80">
                  <td className={tdClass}>
                    <Link className="font-medium text-signal-teal hover:text-teal-700" to={`/lots/${lot.id}`}>
                      {lot.code}
                    </Link>
                  </td>
                  <td className={tdClass}>
                    <StatutBadge statut={lot.statut} />
                  </td>
                  <td className={tdClass}>{lot.produit_nom || '—'}</td>
                  <td className={tdClass}>{formatKg(lot.quantite_disponible_kg)}</td>
                </tr>
              ))}
              {!lots.length && (
                <tr>
                  <td colSpan={4} className={`${tdClass} text-center text-slate-500 py-8`}>
                    Aucun lot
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

export default LotsPage;