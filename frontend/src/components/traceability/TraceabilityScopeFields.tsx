import React from 'react';
import { Field, selectClass } from '@/components/traceability/TraceabilityUi';
import type { useTraceabilityScope } from '@/hooks/useTraceabilityScope';

type Scope = ReturnType<typeof useTraceabilityScope>;

export const TraceabilityScopeFields: React.FC<{
  scope: Scope;
  siteOptional?: boolean;
  /** Texte d’aide orienté filtre (liste) plutôt que création */
  filterMode?: boolean;
  className?: string;
}> = ({ scope, siteOptional = false, filterMode = false, className = '' }) => {
  const {
    isPlatform,
    tenants,
    siteChoices,
    formTenantId,
    setFormTenantId,
    formSiteId,
    setFormSiteId,
    activeTenant,
    activeSite,
  } = scope;

  return (
    <div className={`grid grid-cols-1 sm:grid-cols-2 gap-3 ${className}`}>
      {isPlatform ? (
        <Field label="Organisation" hint="Administrateur plateforme">
          <select
            className={selectClass}
            value={formTenantId ?? ''}
            onChange={(e) => {
              const tid = e.target.value ? Number(e.target.value) : null;
              setFormTenantId(tid);
              setFormSiteId(null);
            }}
          >
            <option value="">Choisir une organisation…</option>
            {tenants.map((t) => (
              <option key={t.id} value={t.id}>
                {t.name} ({t.code})
              </option>
            ))}
          </select>
        </Field>
      ) : (
        <Field label="Organisation">
          <p className="text-sm font-medium text-core-navy py-2">
            {activeTenant ? `${activeTenant.name} (${activeTenant.code})` : '—'}
          </p>
        </Field>
      )}

      <Field
        label="Site"
        hint={
          siteOptional
            ? filterMode
              ? 'Optionnel : filtrer par site, ou laisser vide pour tous'
              : 'Optionnel : laisser vide pour un parcours au niveau organisation'
            : !isPlatform && siteChoices.length <= 1
              ? 'Site lié à votre compte'
              : undefined
        }
      >
        {siteChoices.length === 0 ? (
          <p className="text-sm text-slate-500 py-2">
            {isPlatform && !formTenantId
              ? 'Choisissez d’abord une organisation.'
              : 'Aucun site disponible.'}
          </p>
        ) : (
          <select
            className={selectClass}
            value={formSiteId ?? ''}
            onChange={(e) => setFormSiteId(e.target.value ? Number(e.target.value) : null)}
          >
            {siteOptional && <option value="">— Tous les sites —</option>}
            {!siteOptional && <option value="">Choisir un site…</option>}
            {siteChoices.map((s) => (
              <option key={s.id} value={s.id}>
                {s.name} ({s.code})
              </option>
            ))}
          </select>
        )}
      </Field>

      {!isPlatform && activeSite && formSiteId === activeSite.id && siteChoices.length > 1 && (
        <p className="sm:col-span-2 text-xs text-slate-500">
          Site actif dans l’application : {activeSite.name}. Vous pouvez en choisir un autre parmi vos affectations.
        </p>
      )}
    </div>
  );
};