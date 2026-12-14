import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  MagnifyingGlassIcon,
  PlusIcon,
  ScaleIcon,
  QueueListIcon,
} from '@heroicons/react/24/outline';
import lotService, {
  Lot,
  LotPathRun,
  TYPE_OPERATION_OPTIONS,
  WeighingPath,
  typeOperationAllowsMultiLots,
} from '@/services/lotService';
import PathRunRunner from '@/components/traceability/PathRunRunner';
import LotCreateModal from '@/components/traceability/LotCreateModal';
import {
  PageShell,
  ErrorBanner,
  btnPrimary,
  btnSecondary,
  inputClass,
  cardClass,
  traceabilityApiError,
} from '@/components/traceability/TraceabilityUi';

type Phase = 'choose' | 'lot' | 'run' | 'done';

const SIMPLE_PATH_ID = '__simple__';

const stepsMeta = [
  { id: 'choose', label: 'Parcours' },
  { id: 'lot', label: 'Lot' },
  { id: 'run', label: 'Étapes' },
] as const;

const NouvelleOperationPage: React.FC = () => {
  const navigate = useNavigate();
  const [phase, setPhase] = useState<Phase>('choose');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);

  const [publishedPaths, setPublishedPaths] = useState<WeighingPath[]>([]);
  const [selectedPathId, setSelectedPathId] = useState('');

  const [lots, setLots] = useState<Lot[]>([]);
  const [lotSearch, setLotSearch] = useState('');
  const [selectedLotIds, setSelectedLotIds] = useState<string[]>([]);
  const [createOpen, setCreateOpen] = useState(false);

  const [lot, setLot] = useState<Lot | null>(null);
  const [activeRun, setActiveRun] = useState<LotPathRun | null>(null);

  const selectedPath = publishedPaths.find((p) => p.id === selectedPathId);
  const pathType = selectedPath?.type_operation || 'RECEPTION';
  const multiLots = typeOperationAllowsMultiLots(pathType);

  const typeLabel = useMemo(
    () => TYPE_OPERATION_OPTIONS.find((o) => o.value === pathType)?.label || pathType,
    [pathType]
  );

  const activeStepIndex =
    phase === 'choose' ? 0 : phase === 'lot' ? 1 : phase === 'run' || phase === 'done' ? 2 : 0;

  useEffect(() => {
    (async () => {
      setLoading(true);
      try {
        const data = await lotService.listPaths({ page_size: 100 });
        const rows = data?.results || data?.data || data || [];
        const list = Array.isArray(rows) ? rows : [];
        setPublishedPaths(list.filter((p: WeighingPath) => p.latest_version?.is_published));
      } catch (e: unknown) {
        setError(traceabilityApiError(e, 'Chargement impossible'));
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  const loadLots = useCallback(async () => {
    try {
      const params: Record<string, unknown> = { page_size: 80 };
      if (lotSearch.trim()) params.search = lotSearch.trim();
      const data = await lotService.listLots(params);
      const rows = data?.results || data?.data || data || [];
      const list = Array.isArray(rows) ? (rows as Lot[]) : [];
      setLots(list.filter((l) => (l.type_operation || 'RECEPTION') === pathType));
    } catch (e: unknown) {
      setError(traceabilityApiError(e, 'Chargement des lots impossible'));
    }
  }, [lotSearch, pathType]);

  useEffect(() => {
    if (phase !== 'lot') return;
    loadLots();
  }, [phase, loadLots]);

  const refreshRun = useCallback(async () => {
    if (!lot?.id) return;
    const refreshed = await lotService.getLot(lot.id);
    setLot(refreshed);
    const run = (refreshed.path_runs || []).find(
      (r) => r.statut === 'EN_COURS' || r.statut === 'BLOQUE' || r.statut === 'TERMINE'
    );
    setActiveRun(run || null);
    if (run?.statut === 'TERMINE') setPhase('done');
  }, [lot?.id]);

  const confirmPathChoice = () => {
    setError('');
    if (!selectedPathId) {
      setError('Sélectionnez un parcours.');
      return;
    }
    if (selectedPathId === SIMPLE_PATH_ID) {
      navigate('/nouvelle-pesee');
      return;
    }
    setSelectedLotIds([]);
    setPhase('lot');
  };

  const toggleLot = (id: string) => {
    setSelectedLotIds((prev) => {
      if (!multiLots) return [id];
      return prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id];
    });
  };

  const startOnLots = async (lotIds: string[]) => {
    if (!lotIds.length) {
      setError(multiLots ? 'Sélectionnez au moins un lot.' : 'Sélectionnez un lot.');
      return;
    }
    setBusy(true);
    setError('');
    try {
      const primaryId = lotIds[0];
      await lotService.startPath(primaryId, selectedPathId, lotIds);
      const refreshed = await lotService.getLot(primaryId);
      setLot(refreshed);
      const run = (refreshed.path_runs || []).find(
        (r) => r.statut === 'EN_COURS' || r.statut === 'BLOQUE'
      );
      setActiveRun(run || null);
      setPhase('run');
    } catch (e: unknown) {
      setError(traceabilityApiError(e, 'Démarrage impossible'));
    } finally {
      setBusy(false);
    }
  };

  const afterLotCreated = async (created: Lot) => {
    const refreshed = await lotService.getLot(created.id);
    setLot(refreshed);
    const run = (refreshed.path_runs || []).find(
      (r) => r.statut === 'EN_COURS' || r.statut === 'BLOQUE'
    );
    if (run) {
      setActiveRun(run);
      setPhase('run');
      return;
    }
    await startOnLots([created.id]);
  };

  return (
    <PageShell title="Nouvelle opération" backTo="/operations" backLabel="Opérations">
      {error && <ErrorBanner message={error} onDismiss={() => setError('')} />}

      {/* Stepper */}
      <nav className="flex items-center gap-1 text-sm" aria-label="Étapes">
        {stepsMeta.map((s, i) => {
          const done = i < activeStepIndex;
          const current = i === activeStepIndex;
          return (
            <React.Fragment key={s.id}>
              {i > 0 && <span className="mx-1 h-px w-6 bg-slate-200" aria-hidden />}
              <span
                className={`inline-flex items-center gap-2 rounded-full px-3 py-1 ${
                  current
                    ? 'bg-signal-teal text-white'
                    : done
                      ? 'bg-teal-50 text-signal-teal'
                      : 'bg-slate-100 text-slate-500'
                }`}
              >
                <span className="text-xs font-semibold">{i + 1}</span>
                {s.label}
              </span>
            </React.Fragment>
          );
        })}
        {lot && (
          <Link
            to={`/lots/${lot.id}`}
            className="ml-auto text-sm text-signal-teal hover:underline"
          >
            {lot.code}
          </Link>
        )}
      </nav>

      {phase === 'choose' && (
        <div className="space-y-4">
          {loading ? (
            <p className="text-sm text-slate-500 py-10 text-center">Chargement…</p>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              <button
                type="button"
                onClick={() => setSelectedPathId(SIMPLE_PATH_ID)}
                className={`text-left rounded-xl border bg-white p-5 transition-colors ${
                  selectedPathId === SIMPLE_PATH_ID
                    ? 'border-signal-teal ring-2 ring-signal-teal/25'
                    : 'border-slate-200 hover:border-slate-300'
                }`}
              >
                <div className="flex items-start gap-3">
                  <span className="rounded-lg bg-teal-50 p-2 text-signal-teal">
                    <ScaleIcon className="h-6 w-6" />
                  </span>
                  <div>
                    <p className="font-semibold text-core-navy">Pesée simple</p>
                    <p className="text-xs text-slate-500 mt-1">Réception / expédition</p>
                  </div>
                </div>
              </button>

              {publishedPaths.map((p) => {
                const stepsCount = (p.latest_version?.steps || []).length;
                const selected = selectedPathId === p.id;
                const op =
                  TYPE_OPERATION_OPTIONS.find((o) => o.value === p.type_operation)?.label ||
                  p.type_operation ||
                  'Réception';
                return (
                  <button
                    key={p.id}
                    type="button"
                    onClick={() => setSelectedPathId(p.id)}
                    className={`text-left rounded-xl border bg-white p-5 transition-colors ${
                      selected
                        ? 'border-signal-teal ring-2 ring-signal-teal/25'
                        : 'border-slate-200 hover:border-slate-300'
                    }`}
                  >
                    <div className="flex items-start gap-3">
                      <span className="rounded-lg bg-slate-100 p-2 text-core-navy">
                        <QueueListIcon className="h-6 w-6" />
                      </span>
                      <div className="min-w-0 flex-1">
                        <p className="font-semibold text-core-navy truncate">{p.nom}</p>
                        <p className="text-xs text-slate-500 mt-1">
                          {p.code} · {op} · {stepsCount} étape{stepsCount > 1 ? 's' : ''}
                        </p>
                      </div>
                    </div>
                  </button>
                );
              })}
            </div>
          )}

          <div className="flex justify-end">
            <button
              type="button"
              className={btnPrimary}
              disabled={!selectedPathId}
              onClick={confirmPathChoice}
            >
              Continuer
            </button>
          </div>
        </div>
      )}

      {phase === 'lot' && (
        <div className={`${cardClass} space-y-4`}>
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-sm font-semibold text-core-navy">
                {multiLots ? 'Lots' : 'Lot'} · {typeLabel}
              </h2>
              {selectedPath && (
                <p className="text-xs text-slate-500 mt-0.5">
                  {selectedPath.code} · {selectedPath.nom}
                </p>
              )}
            </div>
            <div className="flex flex-wrap gap-2">
              <button type="button" className={btnSecondary} onClick={() => setPhase('choose')}>
                Retour
              </button>
              <button
                type="button"
                className={btnSecondary}
                onClick={() => setCreateOpen(true)}
              >
                <PlusIcon className="h-4 w-4" />
                Nouveau lot
              </button>
            </div>
          </div>

          <div className="relative">
            <MagnifyingGlassIcon className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
            <input
              className={`${inputClass} pl-9`}
              value={lotSearch}
              onChange={(e) => setLotSearch(e.target.value)}
              placeholder="Rechercher…"
            />
          </div>

          <div className="divide-y divide-slate-100 rounded-xl border border-slate-200 overflow-hidden max-h-72 overflow-y-auto">
            {lots.map((l) => {
              const checked = selectedLotIds.includes(l.id);
              return (
                <button
                  key={l.id}
                  type="button"
                  onClick={() => toggleLot(l.id)}
                  className={`w-full flex items-center gap-3 px-4 py-3 text-left text-sm transition-colors ${
                    checked ? 'bg-teal-50' : 'bg-white hover:bg-slate-50'
                  }`}
                >
                  <span
                    className={`h-4 w-4 shrink-0 rounded border ${
                      checked
                        ? 'border-signal-teal bg-signal-teal'
                        : 'border-slate-300 bg-white'
                    } ${multiLots ? '' : 'rounded-full'}`}
                  />
                  <span className="font-medium text-core-navy">{l.code}</span>
                  <span className="text-slate-500 truncate">
                    {l.produit_nom || 'Sans produit'}
                  </span>
                  <span className="ml-auto text-xs text-slate-400">{l.statut}</span>
                </button>
              );
            })}
            {!lots.length && (
              <p className="px-4 py-8 text-center text-sm text-slate-500">
                Aucun lot {typeLabel.toLowerCase()}. Créez-en un.
              </p>
            )}
          </div>

          <div className="flex justify-end">
            <button
              type="button"
              className={btnPrimary}
              disabled={busy || !selectedLotIds.length}
              onClick={() => startOnLots(selectedLotIds)}
            >
              {busy ? 'Démarrage…' : 'Démarrer'}
            </button>
          </div>
        </div>
      )}

      {(phase === 'run' || phase === 'done') && lot && activeRun && (
        <div className={`${cardClass} space-y-4`}>
          <PathRunRunner
            run={activeRun}
            lotId={lot.id}
            onRefresh={refreshRun}
            onError={setError}
            onFinished={() => setPhase('done')}
          />
          {phase === 'done' && (
            <div className="flex flex-wrap gap-2 border-t border-slate-100 pt-4">
              <Link to={`/lots/${lot.id}`} className={btnSecondary}>
                Voir le lot
              </Link>
              <Link to="/stocks" className={btnSecondary}>
                Mise en stock
              </Link>
              <button
                type="button"
                className={btnPrimary}
                onClick={() => {
                  setPhase('choose');
                  setSelectedPathId('');
                  setLot(null);
                  setActiveRun(null);
                  setSelectedLotIds([]);
                }}
              >
                Nouvelle opération
              </button>
            </div>
          )}
        </div>
      )}

      <LotCreateModal
        open={createOpen}
        onClose={() => setCreateOpen(false)}
        lockedTypeOperation={pathType}
        pathId={selectedPathId}
        onCreated={afterLotCreated}
      />
    </PageShell>
  );
};

export default NouvelleOperationPage;
