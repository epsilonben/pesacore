import type { ReactNode } from 'react';
import { ArrowPathIcon, MagnifyingGlassIcon, ScaleIcon } from '@heroicons/react/24/outline';

export type RecentOp = {
  id: string | number;
  date: string;
  time: string;
  type: string;
  product: string;
  partner: string;
  status: 'completed' | 'pending' | 'rejected' | 'progress';
};

export type RecentMovement = {
  id: string | number;
  date: string;
  time: string;
  type: string;
  product: string;
  warehouse: string;
  quantity: string;
  status: 'completed' | 'pending' | 'rejected' | 'progress';
};

export type RecentLot = {
  id: string | number;
  code: string;
  product: string;
  site: string;
  status: 'good' | 'reject' | 'pending';
};

const statusOp = {
  completed: { label: 'Complétée', className: 'text-brand-green' },
  pending: { label: 'En attente', className: 'text-amber-500' },
  rejected: { label: 'Refoulée', className: 'text-red-500' },
  progress: { label: 'En cours', className: 'text-signal-teal' },
};

const statusLot = {
  good: { label: 'OK', className: 'text-brand-green' },
  reject: { label: 'Anomalie', className: 'text-red-500' },
  pending: { label: 'En cours', className: 'text-amber-500' },
};

function TableShell({
  title,
  icon: Icon,
  emptyLabel,
  headers,
  children,
  colSpan,
  hasRows,
}: {
  title: string;
  icon: typeof ScaleIcon;
  emptyLabel: string;
  headers: string[];
  children: ReactNode;
  colSpan: number;
  hasRows: boolean;
}) {
  return (
    <article className="dash-card">
      <div className="flex items-center gap-2.5 mb-3.5 flex-wrap">
        <div className="w-8 h-8 rounded-md bg-signal-teal-soft flex items-center justify-center">
          <Icon className="h-4 w-4 text-signal-teal" />
        </div>
        <b className="text-sm text-core-navy">{title}</b>
        <div className="ml-auto flex items-center gap-1.5 bg-[#F4F6FA] rounded-md px-3 py-2 text-xs text-app-muted">
          <MagnifyingGlassIcon className="h-3.5 w-3.5" />
          Recherche
        </div>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-xs">
          <thead>
            <tr className="text-left text-app-muted font-medium border-b border-app-line">
              {headers.map((h) => (
                <th key={h} className="py-2.5 px-2">
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {!hasRows ? (
              <tr>
                <td colSpan={colSpan} className="py-8 text-center text-app-muted">
                  {emptyLabel}
                </td>
              </tr>
            ) : (
              children
            )}
          </tbody>
        </table>
      </div>
    </article>
  );
}

export function RecentOperationsTable({ rows }: { rows: RecentOp[] }) {
  return (
    <TableShell
      title="Opérations"
      icon={ScaleIcon}
      emptyLabel="Aucune opération récente"
      headers={['Date', 'Heure', 'Type', 'Produit', 'Partenaire', 'Statut']}
      colSpan={6}
      hasRows={rows.length > 0}
    >
      {rows.map((r) => {
        const st = statusOp[r.status];
        return (
          <tr key={r.id} className="border-b border-app-line text-[#374151]">
            <td className="py-3 px-2 whitespace-nowrap">{r.date}</td>
            <td className="py-3 px-2 whitespace-nowrap">{r.time}</td>
            <td className="py-3 px-2 font-semibold text-core-navy">{r.type}</td>
            <td className="py-3 px-2 font-semibold text-core-navy">{r.product}</td>
            <td className="py-3 px-2">{r.partner}</td>
            <td className={`py-3 px-2 font-semibold ${st.className}`}>{st.label}</td>
          </tr>
        );
      })}
    </TableShell>
  );
}

export function RecentMovementsTable({ rows }: { rows: RecentMovement[] }) {
  return (
    <TableShell
      title="Mouvements"
      icon={ArrowPathIcon}
      emptyLabel="Aucun mouvement récent"
      headers={['Date', 'Heure', 'Type', 'Produit', 'Magasin', 'Quantité', 'Statut']}
      colSpan={7}
      hasRows={rows.length > 0}
    >
      {rows.map((r) => {
        const st = statusOp[r.status];
        return (
          <tr key={r.id} className="border-b border-app-line text-[#374151]">
            <td className="py-3 px-2 whitespace-nowrap">{r.date}</td>
            <td className="py-3 px-2 whitespace-nowrap">{r.time}</td>
            <td className="py-3 px-2 font-semibold text-core-navy">{r.type}</td>
            <td className="py-3 px-2 font-semibold text-core-navy">{r.product}</td>
            <td className="py-3 px-2">{r.warehouse}</td>
            <td className="py-3 px-2">{r.quantity}</td>
            <td className={`py-3 px-2 font-semibold ${st.className}`}>{st.label}</td>
          </tr>
        );
      })}
    </TableShell>
  );
}

export function RecentLotsTable({ rows }: { rows: RecentLot[] }) {
  return (
    <TableShell
      title="Lots"
      icon={MagnifyingGlassIcon}
      emptyLabel="Aucun lot récent"
      headers={['Lot', 'Produit', 'Site', 'Statut']}
      colSpan={4}
      hasRows={rows.length > 0}
    >
      {rows.map((r) => {
        const st = statusLot[r.status];
        return (
          <tr key={r.id} className="border-b border-app-line text-[#374151]">
            <td className="py-3 px-2 font-semibold text-core-navy">{r.code}</td>
            <td className="py-3 px-2">{r.product}</td>
            <td className="py-3 px-2">{r.site}</td>
            <td className={`py-3 px-2 font-semibold ${st.className}`}>{st.label}</td>
          </tr>
        );
      })}
    </TableShell>
  );
}
