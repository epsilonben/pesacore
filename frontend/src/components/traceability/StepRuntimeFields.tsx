import React, { useEffect, useState } from 'react';
import weighingService from '@/services/weighing';
import lotService from '@/services/lotService';
import SearchableSelect from '@/components/SearchableSelect';
import WeightCapture from '@/components/WeightCapture';
import { Field, inputClass, selectClass } from '@/components/traceability/TraceabilityUi';
import { useAuth } from '@/hooks/useAuth';

export type RuntimeField = {
  id?: number;
  code: string;
  label: string;
  field_type: string;
  obligatoire?: boolean;
  placeholder?: string;
  help_text?: string;
  config?: Record<string, unknown>;
  default_value?: string;
};

type Props = {
  fields: RuntimeField[];
  values: Record<string, unknown>;
  onChange: (code: string, value: unknown) => void;
  requiresWeighing?: boolean;
  /** @deprecated préférer tareWeight + brutWeight */
  capturedWeight?: number | null;
  onWeightCaptured?: (weight: number) => void;
  tareWeight?: number | null;
  brutWeight?: number | null;
  onTareCaptured?: (weight: number) => void;
  onBrutCaptured?: (weight: number) => void;
  ordrePesee?: 'TARE_PUIS_BRUT' | 'BRUT_PUIS_TARE' | '';
  onOrdrePeseeChange?: (ordre: 'TARE_PUIS_BRUT' | 'BRUT_PUIS_TARE') => void;
  lotId?: string;
  stepRunId?: string | number;
};

async function loadReferenceOptions(entity: string): Promise<Array<{ value: string; label: string }>> {
  try {
    if (entity === 'produit') {
      const res = await weighingService.getProduits();
      return (res.results || []).map((p: any) => ({ value: String(p.id), label: p.nom }));
    }
    if (entity === 'magasin') {
      const res = await weighingService.getMagasins({ page_size: 500 });
      return (res.results || []).map((m: any) => ({
        value: String(m.id),
        label: `${m.nom}${m.adresse ? ` — ${m.adresse}` : ''}`,
      }));
    }
    if (entity === 'fournisseur') {
      const res = await weighingService.getFournisseurs({ page_size: 500 });
      return (res?.results || []).map((x: any) => ({ value: String(x.id), label: x.nom }));
    }
    if (entity === 'client') {
      const res = await weighingService.getClients({ page_size: 500 });
      return (res?.results || []).map((x: any) => ({ value: String(x.id), label: x.nom }));
    }
    if (entity === 'chauffeur') {
      const res = await weighingService.getChauffeurs({ page_size: 500 });
      return (res?.results || []).map((x: any) => ({
        value: String(x.id),
        label: x.nom || x.full_name || String(x.id),
      }));
    }
    if (entity === 'camion') {
      const res = await weighingService.getCamions({ page_size: 500 });
      return (res?.results || []).map((x: any) => ({
        value: String(x.id),
        label: x.immatriculation || x.numero || String(x.id),
      }));
    }
    if (entity === 'transporteur') {
      const res = await weighingService.getTransporteurs({ page_size: 500 });
      return (res?.results || []).map((x: any) => ({ value: String(x.id), label: x.nom }));
    }
    if (entity === 'exportateur') {
      const res = await weighingService.getExportateurs({ page_size: 500 });
      return (res?.results || []).map((x: any) => ({ value: String(x.id), label: x.nom }));
    }
    if (entity === 'lot') {
      const rows = await lotService.searchLots();
      return (rows || []).map((l: any) => ({
        value: String(l.id),
        label: `${l.code}${l.produit_nom ? ` · ${l.produit_nom}` : ''}`,
      }));
    }
  } catch {
    return [];
  }
  return [];
}

const ReferenceField: React.FC<{
  field: RuntimeField;
  value: unknown;
  onChange: (v: string) => void;
}> = ({ field, value, onChange }) => {
  const [options, setOptions] = useState<Array<{ value: string; label: string }>>([]);
  const entity = String((field.config as any)?.entity || '');

  useEffect(() => {
    if (!entity) return;
    loadReferenceOptions(entity).then(setOptions);
  }, [entity]);

  return (
    <SearchableSelect
      value={value != null ? String(value) : ''}
      onChange={onChange}
      options={options}
      placeholder={field.placeholder || `Sélectionner ${field.label.toLowerCase()}`}
      className="w-full"
    />
  );
};

const FileField: React.FC<{
  field: RuntimeField;
  value: unknown;
  onChange: (v: unknown) => void;
  lotId?: string;
  stepRunId?: string | number;
}> = ({ field, value, onChange, lotId, stepRunId }) => {
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');
  const accept = String((field.config as any)?.accept || '.pdf,.jpg,.jpeg,.png,.doc,.docx');
  const maxMb = Number((field.config as any)?.max_size_mb || 10);
  const current = value as { document_id?: string; nom?: string } | string | null;

  const handleFile = async (file: File | null) => {
    if (!file) {
      onChange('');
      return;
    }
    if (file.size > maxMb * 1024 * 1024) {
      setError(`Fichier trop volumineux (max ${maxMb} Mo)`);
      return;
    }
    setError('');
    setUploading(true);
    try {
      const doc = await lotService.uploadStepDocument({
        file,
        lotId,
        stepRunId,
        typeDocument: field.code,
      });
      onChange({
        document_id: doc?.id,
        nom: doc?.nom || file.name,
      });
    } catch (e: any) {
      setError(e?.response?.data?.message || e?.message || 'Upload impossible');
    } finally {
      setUploading(false);
    }
  };

  const displayName =
    typeof current === 'object' && current
      ? current.nom || current.document_id
      : typeof current === 'string'
        ? current
        : '';

  return (
    <div className="space-y-2">
      <input
        className={inputClass}
        type="file"
        accept={accept}
        disabled={uploading}
        onChange={(e) => handleFile(e.target.files?.[0] || null)}
      />
      {uploading && <p className="text-xs text-slate-500">Envoi en cours…</p>}
      {displayName && (
        <p className="text-xs text-emerald-700">Fichier : {displayName}</p>
      )}
      {error && <p className="text-xs text-rose-600">{error}</p>}
    </div>
  );
};

function fieldOptions(field: RuntimeField): Array<{ value: string; label: string }> {
  const opts = ((field.config as any)?.options || []) as Array<{ value: string; label: string }>;
  if (opts.length) return opts;
  if (field.field_type === 'BOOLEAN') {
    return [
      { value: 'oui', label: 'Oui' },
      { value: 'non', label: 'Non' },
    ];
  }
  return [];
}

const StepRuntimeFields: React.FC<Props> = ({
  fields,
  values,
  onChange,
  requiresWeighing,
  tareWeight = null,
  brutWeight = null,
  onTareCaptured,
  onBrutCaptured,
  ordrePesee = '',
  onOrdrePeseeChange,
  lotId,
  stepRunId,
}) => {
  const { user } = useAuth();
  const siteId = user?.sites?.[0]?.id ? String(user.sites[0].id) : undefined;
  const tare = tareWeight != null && tareWeight > 0 ? tareWeight : null;
  const brut = brutWeight != null && brutWeight > 0 ? brutWeight : null;
  const net = tare != null && brut != null ? Math.abs(brut - tare) : null;

  const captureTare = (weight: number) => {
    if (!ordrePesee && brut == null) onOrdrePeseeChange?.('TARE_PUIS_BRUT');
    if (!ordrePesee && brut != null) onOrdrePeseeChange?.('BRUT_PUIS_TARE');
    onTareCaptured?.(weight);
  };
  const captureBrut = (weight: number) => {
    if (!ordrePesee && tare == null) onOrdrePeseeChange?.('BRUT_PUIS_TARE');
    if (!ordrePesee && tare != null) onOrdrePeseeChange?.('TARE_PUIS_BRUT');
    onBrutCaptured?.(weight);
  };

  return (
    <div className="space-y-4">
      {requiresWeighing && (
        <div className="space-y-3 rounded-xl border border-slate-200 bg-white p-3">
          <div>
            <p className="text-sm font-medium text-core-navy">Pesée tare / brut</p>
          </div>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-3">
            <div className="rounded-lg border border-slate-100 bg-slate-50/60 p-2">
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500 mb-2">
                Tare (à vide)
              </p>
              <WeightCapture
                siteId={siteId}
                mode="tare"
                onWeightCaptured={(w) => captureTare(Number(w.weight))}
                onWeightChange={(w) => {
                  if (w != null) captureTare(w);
                }}
                hasExistingWeight={tare != null}
                existingWeight={tare ?? undefined}
              />
              {tare != null && (
                <p className="mt-2 text-sm text-emerald-700">
                  Tare : {tare.toLocaleString('fr-FR')} kg
                </p>
              )}
            </div>
            <div className="rounded-lg border border-slate-100 bg-slate-50/60 p-2">
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500 mb-2">
                Brut (à charge)
              </p>
              <WeightCapture
                siteId={siteId}
                mode="gross"
                onWeightCaptured={(w) => captureBrut(Number(w.weight))}
                onWeightChange={(w) => {
                  if (w != null) captureBrut(w);
                }}
                hasExistingWeight={brut != null}
                existingWeight={brut ?? undefined}
              />
              {brut != null && (
                <p className="mt-2 text-sm text-emerald-700">
                  Brut : {brut.toLocaleString('fr-FR')} kg
                </p>
              )}
            </div>
          </div>
          {net != null && (
            <div className="rounded-lg border border-signal-teal/30 bg-teal-50 px-3 py-2 text-sm text-core-navy">
              <span className="font-medium">Poids net d’étape :</span>{' '}
              {net.toLocaleString('fr-FR')} kg
              {ordrePesee ? (
                <span className="text-xs text-slate-500 ml-2">
                  ({ordrePesee === 'BRUT_PUIS_TARE' ? 'brut puis tare' : 'tare puis brut'})
                </span>
              ) : null}
            </div>
          )}
        </div>
      )}

      {(fields || [])
        .filter((f) => f)
        .map((field) => (
          <Field
            key={field.code}
            label={`${field.label}${field.obligatoire ? ' *' : ''}`}
            hint={field.help_text}
          >
            {field.field_type === 'TEXTAREA' ? (
              <textarea
                className={inputClass}
                rows={3}
                value={String(values[field.code] ?? '')}
                placeholder={field.placeholder}
                onChange={(e) => onChange(field.code, e.target.value)}
              />
            ) : field.field_type === 'BOOLEAN' ? (
              <div className="flex flex-wrap gap-4">
                {fieldOptions(field).map((o) => (
                  <label key={o.value} className="inline-flex items-center gap-2 text-sm text-slate-700">
                    <input
                      type="radio"
                      name={`field-${field.code}`}
                      checked={String(values[field.code] ?? '') === String(o.value)}
                      onChange={() => onChange(field.code, o.value)}
                    />
                    {o.label}
                  </label>
                ))}
              </div>
            ) : field.field_type === 'SELECT' ? (
              <select
                className={selectClass}
                value={String(values[field.code] ?? '')}
                onChange={(e) => onChange(field.code, e.target.value)}
              >
                <option value="">Choisir…</option>
                {fieldOptions(field).map((o) => (
                  <option key={o.value} value={o.value}>
                    {o.label}
                  </option>
                ))}
              </select>
            ) : field.field_type === 'FILE' ? (
              <FileField
                field={field}
                value={values[field.code]}
                onChange={(v) => onChange(field.code, v)}
                lotId={lotId}
                stepRunId={stepRunId}
              />
            ) : field.field_type === 'REFERENCE' ? (
              <ReferenceField
                field={field}
                value={values[field.code]}
                onChange={(v) => onChange(field.code, v)}
              />
            ) : (
              <input
                className={inputClass}
                type={field.field_type === 'NUMBER' ? 'number' : field.field_type === 'DATE' ? 'date' : 'text'}
                step={field.field_type === 'NUMBER' ? '0.01' : undefined}
                value={String(values[field.code] ?? '')}
                placeholder={field.placeholder}
                onChange={(e) =>
                  onChange(
                    field.code,
                    field.field_type === 'NUMBER'
                      ? e.target.value === ''
                        ? ''
                        : Number(e.target.value)
                      : e.target.value
                  )
                }
              />
            )}
          </Field>
        ))}
    </div>
  );
};

export default StepRuntimeFields;
