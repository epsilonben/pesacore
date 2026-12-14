import React from 'react';
import { PlusIcon, TrashIcon } from '@heroicons/react/24/outline';
import { Field, btnSecondary, inputClass, selectClass } from '@/components/traceability/TraceabilityUi';

export type PathStepDraft = {
  clientKey?: string;
  code: string;
  nom: string;
  comportement: string;
  obligatoire: boolean;
  ordre: number;
};

function newStepKey() {
  return `stp_${Math.random().toString(36).slice(2, 10)}_${Date.now().toString(36)}`;
}

export const STEP_BEHAVIORS = [
  { value: 'SUIVI', label: 'Suivi simple' },
  { value: 'PESEE', label: 'Pesée requise' },
  { value: 'VALIDATION', label: 'Validation requise' },
  { value: 'PESEE_VALIDATION', label: 'Pesée + validation' },
  { value: 'DOCUMENTS', label: 'Documents justificatifs' },
];

export const defaultPathSteps = (): PathStepDraft[] => [
  { clientKey: newStepKey(), code: 'RECEPTION', nom: 'Réception', comportement: 'SUIVI', obligatoire: true, ordre: 1 },
  { clientKey: newStepKey(), code: 'CONTROLE', nom: 'Contrôle qualité', comportement: 'VALIDATION', obligatoire: true, ordre: 2 },
  { clientKey: newStepKey(), code: 'VALIDATION', nom: 'Validation finale', comportement: 'VALIDATION', obligatoire: true, ordre: 3 },
];

export function PathStepEditor({
  steps,
  onChange,
}: {
  steps: PathStepDraft[];
  onChange: (next: PathStepDraft[]) => void;
}) {
  const update = (index: number, patch: Partial<PathStepDraft>) => {
    onChange(steps.map((s, i) => (i === index ? { ...s, ...patch } : s)));
  };

  const add = () => {
    const n = steps.length + 1;
    onChange([
      ...steps,
      {
        clientKey: newStepKey(),
        code: `ETAPE_${n}`,
        nom: `Étape ${n}`,
        comportement: 'SUIVI',
        obligatoire: true,
        ordre: n,
      },
    ]);
  };

  const remove = (index: number) => {
    onChange(
      steps.filter((_, i) => i !== index).map((s, i) => ({ ...s, ordre: i + 1 }))
    );
  };

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between gap-2">
        <p className="text-sm font-medium text-core-navy">Étapes du parcours</p>
        <button type="button" onClick={add} className={btnSecondary}>
          <PlusIcon className="h-4 w-4" />
          Ajouter une étape
        </button>
      </div>
      {steps.map((step, index) => (
        <div
          key={step.clientKey || `step-${index}`}
          className="rounded-lg border border-slate-200 bg-slate-50/60 p-3 grid grid-cols-1 sm:grid-cols-12 gap-3"
        >
          <div className="sm:col-span-1 flex items-center text-xs font-semibold text-slate-400">
            {index + 1}
          </div>
          <Field label="Code" className="sm:col-span-3">
            <input
              className={inputClass}
              value={step.code}
              onChange={(e) => update(index, { code: e.target.value.toUpperCase() })}
            />
          </Field>
          <Field label="Libellé" className="sm:col-span-4">
            <input
              className={inputClass}
              value={step.nom}
              onChange={(e) => update(index, { nom: e.target.value })}
            />
          </Field>
          <Field label="Comportement" className="sm:col-span-4">
            <select
              className={selectClass}
              value={step.comportement}
              onChange={(e) => update(index, { comportement: e.target.value })}
            >
              {STEP_BEHAVIORS.map((b) => (
                <option key={b.value} value={b.value}>
                  {b.label}
                </option>
              ))}
            </select>
          </Field>
          <label className="sm:col-span-10 flex items-center gap-2 text-sm text-slate-700">
            <input
              type="checkbox"
              checked={step.obligatoire}
              onChange={(e) => update(index, { obligatoire: e.target.checked })}
            />
            Étape obligatoire
          </label>
          <div className="sm:col-span-2 flex items-end justify-end">
            <button
              type="button"
              onClick={() => remove(index)}
              disabled={steps.length <= 1}
              className="p-2 text-rose-600 hover:bg-rose-50 rounded-lg disabled:opacity-30"
              aria-label="Supprimer l’étape"
            >
              <TrashIcon className="h-5 w-5" />
            </button>
          </div>
        </div>
      ))}
      <p className="text-xs text-slate-500">
        L’ordre est celui de la liste. Après publication, créez une nouvelle version pour modifier les étapes
        (les lots déjà en cours gardent l’ancienne version).
      </p>
    </div>
  );
}