import React, { useState } from 'react';
import lotService, { LotPathRun } from '@/services/lotService';
import StepRuntimeFields from '@/components/traceability/StepRuntimeFields';
import {
  Field,
  btnPrimary,
  btnSecondary,
  inputClass,
  traceabilityApiError,
} from '@/components/traceability/TraceabilityUi';

type PathRunRunnerProps = {
  run: LotPathRun;
  lotId: string;
  onRefresh: () => void | Promise<void>;
  onError?: (message: string) => void;
  onFinished?: (run: LotPathRun) => void;
};

const PathRunRunner: React.FC<PathRunRunnerProps> = ({
  run,
  lotId,
  onRefresh,
  onError,
  onFinished,
}) => {
  const [stepNotes, setStepNotes] = useState('');
  const [stepFieldValues, setStepFieldValues] = useState<Record<string, unknown>>({});
  const [tareWeight, setTareWeight] = useState<number | null>(null);
  const [brutWeight, setBrutWeight] = useState<number | null>(null);
  const [ordrePesee, setOrdrePesee] = useState<'TARE_PUIS_BRUT' | 'BRUT_PUIS_TARE' | ''>('');
  const [saving, setSaving] = useState(false);

  const currentStep = (run.step_runs || []).find(
    (s) => s.statut === 'IN_PROGRESS' || s.statut === 'PENDING'
  );
  const needsWeighing =
    currentStep?.comportement === 'PESEE' || currentStep?.comportement === 'PESEE_VALIDATION';
  const dualReady =
    !needsWeighing ||
    (tareWeight != null && tareWeight > 0 && brutWeight != null && brutWeight > 0);

  const resetWeights = () => {
    setTareWeight(null);
    setBrutWeight(null);
    setOrdrePesee('');
  };

  const handleCompleteStep = async (stepId: number, extra: Record<string, unknown> = {}) => {
    if (needsWeighing && !dualReady) {
      onError?.('Saisissez la tare et le brut avant de valider l’étape.');
      return;
    }
    setSaving(true);
    try {
      const payload: Record<string, unknown> = {
        observations: stepNotes,
        field_values: stepFieldValues,
        ...extra,
      };
      if (needsWeighing) {
        payload.poids_tare_kg = tareWeight;
        payload.poids_brut_kg = brutWeight;
        payload.ordre_pesee = ordrePesee || 'TARE_PUIS_BRUT';
      }
      const updated = (await lotService.completeStep(stepId, payload)) as LotPathRun | undefined;
      setStepNotes('');
      setStepFieldValues({});
      resetWeights();
      await onRefresh();
      if (updated?.statut === 'TERMINE') {
        onFinished?.(updated);
      }
    } catch (e: unknown) {
      onError?.(traceabilityApiError(e, 'Étape impossible à valider'));
    } finally {
      setSaving(false);
    }
  };

  if (run.statut === 'TERMINE') {
    return (
      <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-900 space-y-1">
        <p>
          Parcours terminé{run.path_code ? ` · ${run.path_code}` : ''}
          {run.path_nom ? ` · ${run.path_nom}` : ''}
        </p>
        {run.poids_net_final_kg != null && (
          <p className="font-medium">
            Poids net final : {Number(run.poids_net_final_kg).toLocaleString('fr-FR')} kg
          </p>
        )}
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <p className="text-sm text-slate-600">
        {run.path_code}
        {run.path_nom ? ` · ${run.path_nom}` : ''}
        {run.type_operation ? ` · ${run.type_operation}` : ''} · {run.statut.replace(/_/g, ' ')}
      </p>
      {(run.run_lots || []).length > 1 && (
        <p className="text-xs text-slate-500">
          Lots : {(run.run_lots || []).map((l) => l.lot_code || l.lot).join(', ')}
        </p>
      )}
      <ol className="text-sm space-y-2">
        {(run.step_runs || [])
          .slice()
          .sort((a, b) => a.ordre - b.ordre)
          .map((s) => (
            <li
              key={s.id}
              className={`flex justify-between gap-2 py-1 border-b border-slate-100 ${
                s.statut === 'IN_PROGRESS' ? 'font-medium text-core-navy' : 'text-slate-600'
              }`}
            >
              <span>
                {s.ordre}. {s.step_nom}
                <span className="text-xs text-slate-400"> · {s.comportement}</span>
                {s.poids_net_kg != null && (
                  <span className="text-xs text-emerald-700">
                    {' '}
                    · net {Number(s.poids_net_kg).toLocaleString('fr-FR')} kg
                  </span>
                )}
              </span>
              <span className="text-xs uppercase tracking-wide text-slate-500">
                {s.statut.replace(/_/g, ' ')}
              </span>
            </li>
          ))}
      </ol>

      {currentStep && run.statut === 'EN_COURS' && (
        <div className="space-y-4 border-t border-slate-100 pt-4">
          <p className="text-sm font-medium text-core-navy">
            Étape en cours : {currentStep.step_nom}
          </p>
          <StepRuntimeFields
            fields={currentStep.fields || []}
            values={stepFieldValues}
            onChange={(code, value) =>
              setStepFieldValues((prev) => ({ ...prev, [code]: value }))
            }
            requiresWeighing={needsWeighing}
            tareWeight={tareWeight}
            brutWeight={brutWeight}
            onTareCaptured={setTareWeight}
            onBrutCaptured={setBrutWeight}
            ordrePesee={ordrePesee}
            onOrdrePeseeChange={setOrdrePesee}
            lotId={lotId}
            stepRunId={currentStep.id}
          />
          <Field label="Observations">
            <input
              className={inputClass}
              value={stepNotes}
              onChange={(e) => setStepNotes(e.target.value)}
              placeholder="Commentaire optionnel"
            />
          </Field>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              className={btnPrimary}
              disabled={saving || !dualReady}
              onClick={() =>
                handleCompleteStep(currentStep.id, {
                  validation_ok:
                    currentStep.comportement === 'VALIDATION' ||
                    currentStep.comportement === 'PESEE_VALIDATION'
                      ? true
                      : undefined,
                })
              }
            >
              {saving ? 'Validation…' : 'Valider l’étape'}
            </button>
            {(currentStep.comportement === 'VALIDATION' ||
              currentStep.comportement === 'PESEE_VALIDATION') && (
              <button
                type="button"
                className={btnSecondary}
                disabled={saving}
                onClick={() => handleCompleteStep(currentStep.id, { validation_ok: false })}
              >
                Rejeter
              </button>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default PathRunRunner;
