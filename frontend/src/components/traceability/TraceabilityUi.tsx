import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowLeftIcon, XMarkIcon } from '@heroicons/react/24/outline';

/** Aligné sur Campagnes / Stocks (slate + signal-teal + core-navy) */
export const inputClass =
  'w-full rounded-lg border border-slate-200 px-3 py-2 text-sm text-core-navy placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-signal-teal/40';

export const selectClass = inputClass;

export const labelClass = 'block text-xs font-medium text-slate-500 mb-1';

export const btnPrimary =
  'inline-flex items-center justify-center gap-2 rounded-lg bg-signal-teal px-4 py-2.5 text-sm font-medium text-white hover:bg-teal-600 transition-colors disabled:opacity-50';

export const btnSecondary =
  'inline-flex items-center justify-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm font-medium text-slate-800 hover:bg-slate-50 disabled:opacity-50';

export const btnDanger =
  'inline-flex items-center justify-center gap-1.5 rounded-lg bg-rose-600 px-3 py-2 text-sm font-medium text-white hover:bg-rose-700 disabled:opacity-50';

export const cardClass = 'rounded-xl border border-slate-200 bg-white p-5 shadow-sm';

export const tableWrapClass = 'overflow-x-auto rounded-xl border border-slate-200 bg-white shadow-sm';

export const thClass =
  'px-4 py-3 text-left text-xs font-semibold uppercase tracking-wide text-slate-500 border-b border-slate-200';

export const tdClass = 'px-4 py-3 text-sm text-slate-700 border-b border-slate-100';

export const LOT_STATUT_STYLES: Record<string, string> = {
  BROUILLON: 'bg-slate-100 text-slate-700',
  OUVERT: 'bg-sky-100 text-sky-800',
  EN_PARCOURS: 'bg-indigo-100 text-indigo-800',
  ELIGIBLE_MAGASIN: 'bg-violet-100 text-violet-800',
  EN_STOCK: 'bg-emerald-100 text-emerald-800',
  RESERVE: 'bg-amber-100 text-amber-900',
  CLOTURE: 'bg-zinc-200 text-zinc-600',
  ANNULE: 'bg-rose-100 text-rose-800',
};

export const StatutBadge: React.FC<{ statut: string }> = ({ statut }) => (
  <span
    className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ${
      LOT_STATUT_STYLES[statut] || 'bg-slate-100 text-slate-700'
    }`}
  >
    {statut.replace(/_/g, ' ')}
  </span>
);

export const PageShell: React.FC<{
  title: string;
  description?: string;
  backTo?: string;
  backLabel?: string;
  actions?: React.ReactNode;
  children: React.ReactNode;
}> = ({ title, description, backTo, backLabel, actions, children }) => (
  <div className="space-y-6 animate-fade-in w-full">
    <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
      <div>
        {backTo && (
          <Link
            to={backTo}
            className="inline-flex items-center gap-1 text-sm text-signal-teal hover:text-teal-700 mb-2"
          >
            <ArrowLeftIcon className="h-4 w-4" />
            {backLabel || 'Retour'}
          </Link>
        )}
        <h1 className="text-2xl font-semibold text-core-navy tracking-tight">{title}</h1>
        {description && <p className="text-sm text-slate-600 mt-1">{description}</p>}
      </div>
      {actions && <div className="flex flex-wrap gap-2 items-center">{actions}</div>}
    </div>
    {children}
  </div>
);

export const ErrorBanner: React.FC<{ message: string; onDismiss?: () => void }> = ({
  message,
  onDismiss,
}) => (
  <div className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800 flex justify-between gap-3">
    <span>{message}</span>
    {onDismiss && (
      <button type="button" onClick={onDismiss} className="shrink-0" aria-label="Fermer">
        <XMarkIcon className="h-4 w-4" />
      </button>
    )}
  </div>
);

export const Field: React.FC<{
  label: string;
  hint?: string;
  children: React.ReactNode;
  className?: string;
}> = ({ label, hint, children, className = '' }) => (
  <div className={className}>
    <label className={labelClass}>{label}</label>
    {children}
    {hint && <p className="mt-1 text-xs text-slate-500">{hint}</p>}
  </div>
);

export function traceabilityApiError(e: unknown, fallback = 'Erreur'): string {
  const err = e as {
    response?: { data?: { message?: string; errors?: unknown } };
    message?: string;
  };
  const data = err.response?.data;
  if (data?.message) {
    return String(data.message);
  }
  if (data?.errors) {
    return typeof data.errors === 'string' ? data.errors : JSON.stringify(data.errors);
  }
  return err.message || fallback;
}

export function formatKg(value?: string | number | null) {
  if (value === null || value === undefined || value === '') return '—';
  const n = typeof value === 'string' ? parseFloat(value) : value;
  if (Number.isNaN(n)) return '—';
  return `${n.toLocaleString('fr-FR', { maximumFractionDigits: 2 })} kg`;
}