import React, { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { PlusIcon, TrashIcon } from '@heroicons/react/24/outline';
import lotService, { WeighingPath } from '@/services/lotService';
import {
  PageShell,
  ErrorBanner,
  btnPrimary,
  btnSecondary,
  btnDanger,
  cardClass,
  tableWrapClass,
  thClass,
  tdClass,
  traceabilityApiError,
} from '@/components/traceability/TraceabilityUi';
import { TraceabilityScopeFields } from '@/components/traceability/TraceabilityScopeFields';
import { useTraceabilityScope } from '@/hooks/useTraceabilityScope';

const WeighingPathsListPage: React.FC = () => {
  const scope = useTraceabilityScope({ siteOptional: true });
  const [paths, setPaths] = useState<WeighingPath[]>([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const params: Record<string, unknown> = {};
      if (scope.isPlatform && scope.formTenantId) {
        params.tenant = scope.formTenantId;
      }
      if (scope.formSiteId) {
        params.site = scope.formSiteId;
      }
      const data = await lotService.listPaths(params);
      const rows = data?.results || data?.data || data || [];
      setPaths(Array.isArray(rows) ? rows : []);
    } catch (e: unknown) {
      setError(traceabilityApiError(e));
    } finally {
      setLoading(false);
    }
  }, [scope.isPlatform, scope.formTenantId, scope.formSiteId]);

  useEffect(() => {
    load();
  }, [load]);

  const publishLatest = async (path: WeighingPath) => {
    const v = path.latest_version;
    if (!v) return;
    try {
      await lotService.publishPathVersion(path.id, v.id);
      await load();
    } catch (e: unknown) {
      setError(traceabilityApiError(e, 'Publication impossible'));
    }
  };

  const deletePath = async (path: WeighingPath) => {
    const ok = window.confirm(
      `Supprimer le parcours « ${path.code} · ${path.nom} » et toutes ses étapes ?\n\n` +
        'Impossible si des lots ont déjà démarré ce parcours.'
    );
    if (!ok) return;
    try {
      await lotService.deletePath(path.id);
      await load();
    } catch (e: unknown) {
      setError(traceabilityApiError(e, 'Suppression impossible'));
    }
  };

  return (
    <PageShell
      title="Parcours multi-étapes"
      actions={
        <Link to="/administration/parcours/nouveau" className={btnPrimary}>
          <PlusIcon className="h-5 w-5" />
          Nouveau parcours
        </Link>
      }
    >
      {error && <ErrorBanner message={error} onDismiss={() => setError('')} />}

      {scope.isPlatform && (
        <div className={cardClass}>
          <h2 className="text-sm font-semibold text-core-navy mb-3">Filtrer la liste</h2>
          <TraceabilityScopeFields scope={scope} siteOptional filterMode />
        </div>
      )}

      {loading ? (
        <p className="text-sm text-slate-500 py-8 text-center">Chargement…</p>
      ) : paths.length === 0 ? (
        <p className="text-sm text-slate-500 text-center py-8 rounded-xl border border-dashed border-slate-200">
          Aucun parcours. Créez-en un pour commencer.
        </p>
      ) : (
        <div className={tableWrapClass}>
          <table className="min-w-full">
            <thead>
              <tr>
                <th className={thClass}>Code</th>
                <th className={thClass}>Nom</th>
                <th className={thClass}>Type</th>
                <th className={thClass}>Version</th>
                <th className={thClass}>Étapes</th>
                <th className={thClass}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {paths.map((p) => {
                const stepsCount = (p.latest_version?.steps || []).length;
                const published = !!p.latest_version?.is_published;
                return (
                  <tr key={p.id} className="hover:bg-slate-50/80">
                    <td className={tdClass}>
                      <Link
                        to={`/administration/parcours/${p.id}`}
                        className="font-medium text-signal-teal hover:text-teal-700"
                      >
                        {p.code}
                      </Link>
                    </td>
                    <td className={tdClass}>{p.nom}</td>
                    <td className={tdClass}>{p.type_operation || 'RECEPTION'}</td>
                    <td className={tdClass}>
                      v{p.latest_version?.version_number ?? '-'}
                      <span className="text-slate-400">
                        {published ? ' · publiée' : ' · brouillon'}
                      </span>
                    </td>
                    <td className={tdClass}>{stepsCount}</td>
                    <td className={tdClass}>
                      <div className="flex flex-wrap gap-2">
                        {!published && p.latest_version && (
                          <button type="button" onClick={() => publishLatest(p)} className={btnPrimary}>
                            Publier
                          </button>
                        )}
                        <Link to={`/administration/parcours/${p.id}`} className={btnSecondary}>
                          Configurer
                        </Link>
                        <button type="button" onClick={() => deletePath(p)} className={btnDanger}>
                          <TrashIcon className="h-4 w-4" />
                          Supprimer
                        </button>
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </PageShell>
  );
};

export default WeighingPathsListPage;
