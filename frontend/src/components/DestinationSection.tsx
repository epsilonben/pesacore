import React, { useState, useEffect, useRef } from 'react';
import SearchableSelect from './SearchableSelect';
import weighingService from '@/services/weighing';
import lotService from '@/services/lotService';
import { useAutocomplete } from '@/hooks/useAutocomplete';

const fieldClass =
  'w-full px-3 py-2 border border-green-300 rounded-lg focus:ring-2 focus:ring-signal-teal focus:border-transparent text-sm bg-white text-core-navy';

interface DestinationSectionProps {
  formData: {
    destination: string;
    magasin: string;
    numeroLot: string;
    lotId?: string;
  };
  onInputChange: (field: string, value: any) => void;
  mode?: 'weighing' | 'lot';
}

const DestinationSection: React.FC<DestinationSectionProps> = ({
  formData,
  onInputChange,
  mode = 'weighing',
}) => {
  const [magasins, setMagasins] = useState<any[]>([]);
  const [lots, setLots] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const { values, loading: loadingAutocomplete } = useAutocomplete('destination');
  const datalistId = 'destination-list';
  const inputRef = useRef<HTMLInputElement>(null);

  const lotLinked = Boolean(formData.lotId);

  useEffect(() => {
    loadMagasins();
    loadLots();
  }, []);

  const loadMagasins = async () => {
    setLoading(true);
    try {
      const response = await weighingService.getMagasins({ page_size: 1000 });
      if (response && response.results) {
        setMagasins(response.results || []);
      }
    } catch (error) {
      console.log('Magasins non disponibles:', error);
      setMagasins([]);
    } finally {
      setLoading(false);
    }
  };

  const loadLots = async () => {
    try {
      const rows = await lotService.searchLots();
      setLots(Array.isArray(rows) ? rows : []);
    } catch {
      setLots([]);
    }
  };

  const magasinOptions = magasins.map((m) => ({
    value: m.id.toString(),
    label: `${m.nom} - ${m.adresse || 'Adresse non renseignée'}`,
  }));

  const lotOptions = [
    { value: '', label: 'Créer un nouveau lot à la pesée' },
    ...lots.map((l) => ({
      value: String(l.id),
      label: `${l.code}${l.produit_nom ? ` · ${l.produit_nom}` : ''} (${l.statut})`,
    })),
  ];

  const handleDestinationChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    onInputChange('destination', e.target.value);
  };

  const handleLotChange = (value: string) => {
    onInputChange('lotId', value);
    if (!value) {
      return;
    }
    const selected = lots.find((l) => String(l.id) === String(value));
    if (selected?.code) {
      onInputChange('numeroLot', selected.code);
    }
  };

  return (
    <div className="bg-green-50 border border-green-200 rounded-lg p-4">
      <h3 className="font-medium text-green-900 text-sm mb-3">DESTINATION / STOCKAGE</h3>

      <div className="space-y-3">
        <div>
          <label className="block text-sm font-medium text-green-800 mb-1">Destination</label>
          <input
            ref={inputRef}
            type="text"
            list={datalistId}
            value={formData.destination}
            onChange={handleDestinationChange}
            placeholder="Lieu de destination"
            className={fieldClass}
            disabled={loadingAutocomplete}
          />
          <datalist id={datalistId}>
            {values.map((value, index) => (
              <option key={index} value={value} />
            ))}
          </datalist>
          {loadingAutocomplete && (
            <div className="mt-1 text-xs text-slate-500">Chargement des suggestions…</div>
          )}
        </div>

        <div>
          <label className="block text-sm font-medium text-green-800 mb-1">Magasin</label>
          <SearchableSelect
            value={formData.magasin || ''}
            onChange={(value) => onInputChange('magasin', value)}
            options={magasinOptions}
            placeholder={loading ? 'Chargement…' : 'Sélectionner un magasin'}
            className="w-full"
            disabled={loading}
          />
        </div>

        {mode !== 'lot' && (
          <div>
            <label className="block text-sm font-medium text-green-800 mb-1">Lot de traçabilité</label>
            <SearchableSelect
              value={formData.lotId || ''}
              onChange={handleLotChange}
              options={lotOptions}
              placeholder="Nouveau lot automatique ou lot existant"
              className="w-full"
            />
            <p className="mt-1 text-xs text-green-800/80">
              Laissez vide pour qu’un lot soit créé à la validation de la pesée.
            </p>
          </div>
        )}

        <div>
          <label className="block text-sm font-medium text-green-800 mb-1">N° lot</label>
          <input
            type="text"
            value={mode === 'lot' ? formData.numeroLot || '' : formData.numeroLot}
            onChange={(e) => {
              if (mode === 'lot') return;
              onInputChange('numeroLot', e.target.value);
              if (lotLinked) onInputChange('lotId', '');
            }}
            readOnly={mode === 'lot' || lotLinked}
            placeholder={
              mode === 'lot'
                ? 'Généré automatiquement à l’enregistrement'
                : lotLinked
                  ? 'Renseigné par le lot sélectionné'
                  : 'Optionnel si nouveau lot'
            }
            className={`${fieldClass} ${mode === 'lot' || lotLinked ? 'bg-slate-50 text-slate-600' : ''}`}
          />
          {mode === 'lot' && (
            <p className="mt-1 text-xs text-green-800/80">
              Le code est attribué par le site de l’utilisateur connecté (séquence LOT).
            </p>
          )}
        </div>
      </div>
    </div>
  );
};

export default DestinationSection;