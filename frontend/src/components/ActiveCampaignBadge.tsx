import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { CalendarDaysIcon } from '@heroicons/react/24/outline';
import campagneService from '@/services/campagneService';
import type { Campagne } from '@/types/weighing';

/** Badge compact campagne active dans le header. */
const ActiveCampaignBadge: React.FC = () => {
  const [campagne, setCampagne] = useState<Campagne | null | undefined>(undefined);

  useEffect(() => {
    let cancelled = false;
    campagneService
      .getActive()
      .then((c) => {
        if (!cancelled) setCampagne(c);
      })
      .catch(() => {
        if (!cancelled) setCampagne(null);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  if (campagne === undefined) return null;

  if (!campagne) {
    return (
      <Link
        to="/campagnes"
        className="hidden lg:inline-flex items-center gap-1.5 text-xs font-medium text-amber-800 bg-amber-50 border border-amber-200 px-2.5 py-1.5 rounded-lg hover:bg-amber-100"
        title="Aucune campagne ouverte"
      >
        <CalendarDaysIcon className="h-4 w-4" />
        Pas de campagne
      </Link>
    );
  }

  const open = campagne.accepte_operations;
  return (
    <Link
      to="/campagnes"
      className={`hidden lg:inline-flex items-center gap-1.5 text-xs font-medium px-2.5 py-1.5 rounded-lg border max-w-[14rem] truncate ${
        open
          ? 'text-emerald-800 bg-emerald-50 border-emerald-200 hover:bg-emerald-100'
          : 'text-amber-800 bg-amber-50 border-amber-200 hover:bg-amber-100'
      }`}
      title={`${campagne.code} — ${campagne.nom} (${campagne.statut_display})`}
    >
      <CalendarDaysIcon className="h-4 w-4 shrink-0" />
      <span className="truncate">{campagne.code}</span>
    </Link>
  );
};

export default ActiveCampaignBadge;
