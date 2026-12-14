import React from 'react';
import { PlusIcon, TrashIcon } from '@heroicons/react/24/outline';
import { Field, btnSecondary, inputClass, selectClass } from '@/components/traceability/TraceabilityUi';

export type PathFieldDraft = {
  /** Clé React stable (ne pas envoyer à l’API) — évite la perte de focus à la saisie du code */
  clientKey?: string;
  code: string;
  label: string;
  field_type: string;
  obligatoire: boolean;
  placeholder?: string;
  help_text?: string;
  config?: Record<string, unknown>;
  default_value?: string;
  ordre: number;
};

export function newFieldClientKey(): string {
  return `fld_${Math.random().toString(36).slice(2, 10)}_${Date.now().toString(36)}`;
}

export const FIELD_TYPES = [
  { value: 'TEXT', label: 'Texte' },
  { value: 'NUMBER', label: 'Nombre' },
  { value: 'TEXTAREA', label: 'Texte long' },
  { value: 'DATE', label: 'Date' },
  { value: 'BOOLEAN', label: 'Deux options (libellés libres)' },
  { value: 'SELECT', label: 'Liste d’options' },
  { value: 'FILE', label: 'Fichier' },
  { value: 'REFERENCE', label: 'Référence métier' },
];

export const REFERENCE_ENTITIES = [
  { value: 'produit', label: 'Produit' },
  { value: 'fournisseur', label: 'Fournisseur' },
  { value: 'client', label: 'Client' },
  { value: 'magasin', label: 'Magasin' },
  { value: 'chauffeur', label: 'Chauffeur' },
  { value: 'camion', label: 'Véhicule' },
  { value: 'transporteur', label: 'Transporteur' },
  { value: 'exportateur', label: 'Exportateur' },
  { value: 'lot', label: 'Lot' },
];

function parseOptionsText(text: string): Array<{ value: string; label: string }> {
  return text
    .split('\n')
    .map((line) => line.trim())
    .filter(Boolean)
    .map((line) => {
      if (line.includes(':')) {
        const [value, ...rest] = line.split(':');
        return { value: value.trim(), label: (rest.join(':') || value).trim() };
      }
      return { value: line, label: line };
    });
}

function optionsToText(options: Array<{ value: string; label: string }> | undefined): string {
  return (options || [])
    .map((o) => (o.value === o.label ? o.label : `${o.value}:${o.label}`))
    .join('\n');
}

export function PathStepFieldEditor({
  fields,
  onChange,
}: {
  fields: PathFieldDraft[];
  onChange: (next: PathFieldDraft[]) => void;
}) {
  const update = (index: number, patch: Partial<PathFieldDraft>) => {
    onChange(fields.map((f, i) => (i === index ? { ...f, ...patch } : f)));
  };

  const updateConfig = (index: number, patch: Record<string, unknown>) => {
    const current = fields[index];
    update(index, { config: { ...(current.config || {}), ...patch } });
  };

  const setFieldType = (index: number, field_type: string) => {
    const defaults: Record<string, unknown> = {};
    if (field_type === 'BOOLEAN') {
      defaults.options = [
        { value: 'oui', label: 'Oui' },
        { value: 'non', label: 'Non' },
      ];
    }
    if (field_type === 'FILE') {
      defaults.accept = '.pdf,.jpg,.jpeg,.png,.doc,.docx';
      defaults.max_size_mb = 10;
    }
    update(index, { field_type, config: defaults });
  };

  const add = () => {
    const n = fields.length + 1;
    onChange([
      ...fields,
      {
        clientKey: newFieldClientKey(),
        code: `champ_${n}`,
        label: `Champ ${n}`,
        field_type: 'TEXT',
        obligatoire: false,
        placeholder: '',
        help_text: '',
        config: {},
        default_value: '',
        ordre: n,
      },
    ]);
  };

  const remove = (index: number) => {
    onChange(fields.filter((_, i) => i !== index).map((f, i) => ({ ...f, ordre: i + 1 })));
  };

  return (
    <div className="space-y-3 rounded-lg border border-dashed border-slate-200 bg-white p-3">
      <div className="flex items-center justify-between gap-2">
        <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
          Champs à renseigner
        </p>
        <button type="button" onClick={add} className={btnSecondary}>
          <PlusIcon className="h-4 w-4" />
          Ajouter un champ
        </button>
      </div>

      {!fields.length && (
        <p className="text-xs text-slate-500">
          Ajoutez du texte, des listes d’options libres, des fichiers ou des références métier.
        </p>
      )}

      {fields.map((field, index) => (
        <div
          key={field.clientKey || `field-${index}`}
          className="rounded-lg border border-slate-200 bg-slate-50/70 p-3 grid grid-cols-1 sm:grid-cols-12 gap-2"
        >
          <Field label="Code" className="sm:col-span-3">
            <input
              className={inputClass}
              value={field.code}
              onChange={(e) =>
                update(index, { code: e.target.value.replace(/\s+/g, '_').toLowerCase() })
              }
            />
          </Field>
          <Field label="Libellé" className="sm:col-span-4">
            <input
              className={inputClass}
              value={field.label}
              onChange={(e) => update(index, { label: e.target.value })}
            />
          </Field>
          <Field label="Type" className="sm:col-span-3">
            <select
              className={selectClass}
              value={field.field_type}
              onChange={(e) => setFieldType(index, e.target.value)}
            >
              {FIELD_TYPES.map((t) => (
                <option key={t.value} value={t.value}>
                  {t.label}
                </option>
              ))}
            </select>
          </Field>
          <div className="sm:col-span-2 flex items-end justify-end">
            <button
              type="button"
              onClick={() => remove(index)}
              className="p-2 text-rose-600 hover:bg-rose-50 rounded-lg"
              aria-label="Retirer le champ"
            >
              <TrashIcon className="h-5 w-5" />
            </button>
          </div>

          {field.field_type === 'REFERENCE' && (
            <Field label="Donnée de référence" className="sm:col-span-6">
              <select
                className={selectClass}
                value={String((field.config as any)?.entity || '')}
                onChange={(e) => updateConfig(index, { entity: e.target.value })}
              >
                <option value="">Choisir…</option>
                {REFERENCE_ENTITIES.map((r) => (
                  <option key={r.value} value={r.value}>
                    {r.label}
                  </option>
                ))}
              </select>
            </Field>
          )}

          {(field.field_type === 'SELECT' || field.field_type === 'BOOLEAN') && (
            <Field
              label={
                field.field_type === 'BOOLEAN'
                  ? 'Deux options (une par ligne)'
                  : 'Options (une par ligne)'
              }
              className="sm:col-span-8"
              hint="Ex. conforme ou OK:Conforme — libellés libres, pas limités à Oui/Non"
            >
              <textarea
                className={inputClass}
                rows={field.field_type === 'BOOLEAN' ? 2 : 4}
                value={optionsToText((field.config as any)?.options)}
                onChange={(e) => {
                  let options = parseOptionsText(e.target.value);
                  if (field.field_type === 'BOOLEAN') {
                    options = options.slice(0, 2);
                    while (options.length < 2) {
                      options.push({
                        value: options.length === 0 ? 'option_a' : 'option_b',
                        label: options.length === 0 ? 'Option A' : 'Option B',
                      });
                    }
                  }
                  updateConfig(index, { options });
                }}
              />
            </Field>
          )}

          {field.field_type === 'FILE' && (
            <>
              <Field
                label="Types acceptés"
                className="sm:col-span-5"
                hint="Ex. .pdf,.png,image/*"
              >
                <input
                  className={inputClass}
                  value={String((field.config as any)?.accept || '')}
                  onChange={(e) => updateConfig(index, { accept: e.target.value })}
                  placeholder=".pdf,.jpg,.png"
                />
              </Field>
              <Field label="Taille max (Mo)" className="sm:col-span-3">
                <input
                  className={inputClass}
                  type="number"
                  min={1}
                  value={Number((field.config as any)?.max_size_mb || 10)}
                  onChange={(e) =>
                    updateConfig(index, { max_size_mb: Number(e.target.value) || 10 })
                  }
                />
              </Field>
            </>
          )}

          {field.field_type !== 'FILE' && field.field_type !== 'BOOLEAN' && (
            <Field label="Placeholder" className="sm:col-span-5">
              <input
                className={inputClass}
                value={field.placeholder || ''}
                onChange={(e) => update(index, { placeholder: e.target.value })}
              />
            </Field>
          )}
          <label className="sm:col-span-5 flex items-center gap-2 text-sm text-slate-700 pt-6">
            <input
              type="checkbox"
              checked={field.obligatoire}
              onChange={(e) => update(index, { obligatoire: e.target.checked })}
            />
            Champ obligatoire
          </label>
        </div>
      ))}
    </div>
  );
}
