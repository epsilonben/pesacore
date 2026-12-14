import React, { useCallback, useEffect, useState } from 'react';
import { PlusIcon } from '@heroicons/react/24/outline';
import lotService, { Lot, MagasinTransfer } from '@/services/lotService';
import weighingService from '@/services/weighing';
import SearchableSelect from '@/components/SearchableSelect';
import {
  PageShell,
  ErrorBanner,
  Field,
  StatutBadge,
  btnPrimary,
  btnSecondary,
  btnDanger,
  inputClass,
  cardClass,
  tableWrapClass,
  thClass,
  tdClass,
} from '@/components/traceability/TraceabilityUi';

const TransfersPage: React.FC = () => {
  const [rows, setRows] = useState<MagasinTransfer[]>([]);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [src, setSrc] = useState('');
  const [dst, setDst] = useState('');
  const [lotId, setLotId] = useState('');
  const [qty, setQty] = useState('');
  const [magasinOptions, setMagasinOptions] = useState<Array<{ value: string; label: string }>>([]);
  const [lotOptions, setLotOptions] = useState<Array<{ value: string; label: string }>>([]);

  const load = useCallback(async () => {
    try {
      const data = await lotService.listTransfers();
      const list = data?.results || data?.data || data || [];
      setRows(Array.isArray(list) ? list : []);
    } catch (e: any) {
      setError(e?.message || 'Erreur de chargement');
    }
  }, []);

  useEffect(() => {
    load();
    (async () => {
      try {
        const [magRes, lotRows] = await Promise.all([
          weighingService.getMagasins({ page_size: 500 }),
          lotService.searchLots(),
        ]);
        const magList = magRes?.results || [];
        setMagasinOptions(
          magList.map((m: { id: number; nom: string; adresse?: string }) => ({
            value: String(m.id),
            label: `${m.nom}${m.adresse ? ` — ${m.adresse}` : ''}`,
          }))
        );
        setLotOptions(
          (lotRows || []).map((l: Lot) => ({
            value: l.id,
            label: `${l.code}${l.produit_nom ? ` · ${l.produit_nom}` : ''}`,
          }))
        );
      } catch {
        setMagasinOptions([]);
        setLotOptions([]);
      }
    })();
  }, [load]);

  const create = async () => {
    if (!src || !dst || !lotId || !qty) {
      setError('Renseignez magasins, lot et quantité.');
      return;
    }
    setBusy(true);
    setError('');
    try {
      await lotService.createTransfer({
        magasin_source_id: Number(src),
        magasin_destination_id: Number(dst),
        lignes: [{ lot_id: lotId, quantite_kg: qty }],
      });
      setLotId('');
      setQty('');
      await load();
    } catch (e: any) {
      setError(e?.message || 'Création impossible');
    } finally {
      setBusy(false);
    }
  };

  const act = async (id: string, action: 'valider' | 'expedier' | 'receptionner' | 'annuler') => {
    setError('');
    try {
      await lotService.transferAction(id, action);
      await load();
    } catch (e: any) {
      setError(e?.message || 'Action impossible');
    }
  };

  return (
    <PageShell
      title="Transferts magasin"
      description="Création → validation → expédition → réception"
    >
      {error && <ErrorBanner message={error} onDismiss={() => setError('')} />}

      <div className={cardClass}>
        <h2 className="text-sm font-semibold text-core-navy mb-4">Nouveau transfert</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3 items-end">
          <Field label="Magasin source">
            <SearchableSelect
              value={src}
              onChange={setSrc}
              options={magasinOptions}
              placeholder="Source"
              className="w-full"
            />
          </Field>
          <Field label="Magasin destination">
            <SearchableSelect
              value={dst}
              onChange={setDst}
              options={magasinOptions}
              placeholder="Destination"
              className="w-full"
            />
          </Field>
          <Field label="Lot">
            <SearchableSelect
              value={lotId}
              onChange={setLotId}
              options={lotOptions}
              placeholder="Sélectionner un lot"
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
            />
          </Field>
        </div>
        <button type="button" onClick={create} disabled={busy} className={`${btnPrimary} mt-4`}>
          <PlusIcon className="h-5 w-5" />
          Créer le transfert
        </button>
      </div>

      <div className={tableWrapClass}>
        <table className="min-w-full">
          <thead>
            <tr>
              <th className={thClass}>Référence</th>
              <th className={thClass}>Statut</th>
              <th className={thClass}>Trajet</th>
              <th className={thClass}>Actions</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((t) => (
              <tr key={t.id} className="hover:bg-slate-50/80">
                <td className={`${tdClass} font-medium text-core-navy`}>{t.reference}</td>
                <td className={tdClass}>
                  <StatutBadge statut={t.statut} />
                </td>
                <td className={tdClass}>
                  {t.magasin_source_nom || t.magasin_source} →{' '}
                  {t.magasin_destination_nom || t.magasin_destination}
                </td>
                <td className={tdClass}>
                  <div className="flex flex-wrap gap-2">
                    {t.statut === 'BROUILLON' && (
                      <button type="button" className={btnSecondary} onClick={() => act(t.id, 'valider')}>
                        Valider
                      </button>
                    )}
                    {(t.statut === 'VALIDE' || t.statut === 'BROUILLON') && (
                      <button type="button" className={btnPrimary} onClick={() => act(t.id, 'expedier')}>
                        Expédier
                      </button>
                    )}
                    {t.statut === 'EXPEDIE' && (
                      <button type="button" className={btnPrimary} onClick={() => act(t.id, 'receptionner')}>
                        Réceptionner
                      </button>
                    )}
                    {!['CONFIRME', 'ANNULE', 'RECU'].includes(t.statut) && (
                      <button type="button" className={btnDanger} onClick={() => act(t.id, 'annuler')}>
                        Annuler
                      </button>
                    )}
                  </div>
                </td>
              </tr>
            ))}
            {!rows.length && (
              <tr>
                <td colSpan={4} className={`${tdClass} text-center text-slate-500 py-8`}>
                  Aucun transfert
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </PageShell>
  );
};

export default TransfersPage;