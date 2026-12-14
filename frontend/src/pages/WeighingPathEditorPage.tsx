import React, { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { ChevronDownIcon, ChevronUpIcon, PlusIcon, TrashIcon } from '@heroicons/react/24/outline';
import lotService, {
  TYPE_OPERATION_OPTIONS,
  TypeOperation,
  WeighingPath,
} from '@/services/lotService';
import {
  PageShell,
  ErrorBanner,
  Field,
  btnPrimary,
  btnSecondary,
  inputClass,
  selectClass,
  cardClass,
  traceabilityApiError,
} from '@/components/traceability/TraceabilityUi';
import { TraceabilityScopeFields } from '@/components/traceability/TraceabilityScopeFields';
import { useTraceabilityScope } from '@/hooks/useTraceabilityScope';
import {
  PathStepFieldEditor,
  newFieldClientKey,
  type PathFieldDraft,
} from '@/components/traceability/PathStepFieldEditor';
import { STEP_BEHAVIORS } from '@/components/traceability/PathStepEditor';

type StepDraft = {
  clientKey: string;
  code: string;
  nom: string;
  comportement: string;
  obligatoire: boolean;
  ordre: number;
  fields: PathFieldDraft[];
};

const newStepClientKey = () =>
  `stp_${Math.random().toString(36).slice(2, 10)}_${Date.now().toString(36)}`;

const blankStep = (n: number): StepDraft => ({
  clientKey: newStepClientKey(),
  code: `ETAPE_${n}`,
  nom: `Étape ${n}`,
  comportement: 'SUIVI',
  obligatoire: true,
  ordre: n,
  fields: [],
});

const WeighingPathEditorPage: React.FC = () => {
  const { id } = useParams();
  const isNew = !id || id === 'nouveau';
  const navigate = useNavigate();
  const scope = useTraceabilityScope({ siteOptional: true });
  const [path, setPath] = useState<WeighingPath | null>(null);
  const [code, setCode] = useState('');
  const [nom, setNom] = useState('');
  const [typeOperation, setTypeOperation] = useState<TypeOperation>('RECEPTION');
  const [steps, setSteps] = useState<StepDraft[]>([blankStep(1)]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(!isNew);
  const [saving, setSaving] = useState(false);

  const hydrateFromPath = useCallback((p: WeighingPath) => {
    setPath(p);
    setCode(p.code);
    setNom(p.nom);
    setTypeOperation((p.type_operation as TypeOperation) || 'RECEPTION');
    const existing = p.latest_version?.steps || [];
    setSteps(
      existing.length
        ? existing.map((s, i) => ({
            clientKey: newStepClientKey(),
            code: s.code,
            nom: s.nom,
            comportement: s.comportement || 'SUIVI',
            obligatoire: s.obligatoire !== false,
            ordre: s.ordre || i + 1,
            fields: ((s as any).fields || []).map((f: any, fi: number) => ({
              clientKey: newFieldClientKey(),
              code: f.code,
              label: f.label,
              field_type: f.field_type || 'TEXT',
              obligatoire: !!f.obligatoire,
              placeholder: f.placeholder || '',
              help_text: f.help_text || '',
              config: f.config || {},
              default_value: f.default_value || '',
              ordre: f.ordre || fi + 1,
            })),
          }))
        : [blankStep(1)]
    );
  }, []);

  useEffect(() => {
    if (isNew) return;
    (async () => {
      setLoading(true);
      try {
        const p = await lotService.getPath(id!);
        hydrateFromPath(p);
      } catch (e: unknown) {
        setError(traceabilityApiError(e, 'Parcours introuvable'));
      } finally {
        setLoading(false);
      }
    })();
  }, [id, isNew, hydrateFromPath]);

  const updateStep = (index: number, patch: Partial<StepDraft>) => {
    setSteps((prev) => prev.map((s, i) => (i === index ? { ...s, ...patch } : s)));
  };

  const addStep = () => setSteps((prev) => [...prev, blankStep(prev.length + 1)]);
  const removeStep = (index: number) => {
    setSteps((prev) =>
      prev.filter((_, i) => i !== index).map((s, i) => ({ ...s, ordre: i + 1, code: s.code || `ETAPE_${i + 1}` }))
    );
  };

  const moveStep = (index: number, direction: -1 | 1) => {
    setSteps((prev) => {
      const target = index + direction;
      if (target < 0 || target >= prev.length) return prev;
      const next = [...prev];
      const tmp = next[index];
      next[index] = next[target];
      next[target] = tmp;
      return next.map((s, i) => ({ ...s, ordre: i + 1 }));
    });
  };

  const validate = (): string | null => {
    if (!nom.trim()) return 'Le nom du parcours est requis.';
    if (!steps.length) return 'Ajoutez au moins une étape.';
    if (steps.some((s) => !s.code.trim() || !s.nom.trim())) {
      return 'Chaque étape doit avoir un code et un libellé.';
    }
    for (const s of steps) {
      if (s.fields.some((f) => !f.code.trim() || !f.label.trim())) {
        return `Champs incomplets sur l’étape ${s.nom}.`;
      }
      if (s.fields.some((f) => f.field_type === 'REFERENCE' && !(f.config as any)?.entity)) {
        return `Référence manquante sur un champ de l’étape ${s.nom}.`;
      }
      if (
        s.fields.some(
          (f) =>
            (f.field_type === 'SELECT' || f.field_type === 'BOOLEAN') &&
            !((f.config as any)?.options || []).length
        )
      ) {
        return `Options manquantes sur un champ de l’étape ${s.nom}.`;
      }
    }
    if (isNew) {
      const scopeErr = scope.validateScope();
      if (scopeErr) return scopeErr;
    }
    return null;
  };

  const payloadSteps = () =>
    steps.map((s, i) => {
      const { clientKey: _sk, ...stepRest } = s;
      return {
        ...stepRest,
        ordre: i + 1,
        fields: s.fields.map((f, fi) => {
          const { clientKey: _fk, ...fieldRest } = f;
          return { ...fieldRest, ordre: fi + 1 };
        }),
      };
    });

  const create = async () => {
    const msg = validate();
    if (msg) {
      setError(msg);
      return;
    }
    setSaving(true);
    setError('');
    try {
      const created = await lotService.createPath({
        nom: nom.trim(),
        type_operation: typeOperation,
        steps: payloadSteps(),
        ...scope.scopePayload(),
      });
      navigate(`/administration/parcours/${created.id}`);
    } catch (e: unknown) {
      setError(traceabilityApiError(e, 'Création impossible'));
    } finally {
      setSaving(false);
    }
  };

  const saveNewVersion = async () => {
    if (!path) return;
    const msg = validate();
    if (msg) {
      setError(msg);
      return;
    }
    setSaving(true);
    setError('');
    try {
      await lotService.addPathVersion(path.id, payloadSteps());
      const refreshed = await lotService.getPath(path.id);
      hydrateFromPath(refreshed);
    } catch (e: unknown) {
      setError(traceabilityApiError(e, 'Enregistrement impossible'));
    } finally {
      setSaving(false);
    }
  };

  const publish = async () => {
    if (!path?.latest_version) return;
    try {
      await lotService.publishPathVersion(path.id, path.latest_version.id);
      const refreshed = await lotService.getPath(path.id);
      hydrateFromPath(refreshed);
    } catch (e: unknown) {
      setError(traceabilityApiError(e, 'Publication impossible'));
    }
  };

  if (loading) {
    return (
      <PageShell title="Parcours" backTo="/administration/parcours" backLabel="Parcours">
        <p className="text-sm text-slate-500 py-8 text-center">Chargement…</p>
      </PageShell>
    );
  }

  return (
    <PageShell
      title={isNew ? 'Nouveau parcours' : `${path?.code || code}`}
      description={isNew ? 'Définir les étapes et les champs de saisie' : path?.nom}
      backTo="/administration/parcours"
      backLabel="Liste des parcours"
      actions={
        !isNew && path?.latest_version && !path.latest_version.is_published ? (
          <button type="button" onClick={publish} className={btnPrimary}>
            Publier la version {path.latest_version.version_number}
          </button>
        ) : undefined
      }
    >
      {error && <ErrorBanner message={error} onDismiss={() => setError('')} />}

      {isNew && (
        <div className={cardClass}>
          <h2 className="text-sm font-semibold text-core-navy mb-4">Périmètre</h2>
          <TraceabilityScopeFields scope={scope} siteOptional />
        </div>
      )}

      <div className={`${cardClass} space-y-4`}>
        <h2 className="text-sm font-semibold text-core-navy">Identification</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {!isNew && (
            <Field label="Code">
              <input
                className={`${inputClass} bg-slate-50 text-slate-600`}
                value={code}
                readOnly
                disabled
              />
            </Field>
          )}
          <Field label="Nom" className={isNew ? undefined : undefined}>
            <input
              className={inputClass}
              value={nom}
              disabled={!isNew && !!path?.latest_version?.is_published}
              onChange={(e) => setNom(e.target.value)}
              placeholder="Parcours réception cacao"
            />
          </Field>
          <Field label="Type d’opération" className={isNew ? 'sm:col-span-2' : 'sm:col-span-2'}>
            <select
              className={selectClass}
              value={typeOperation}
              disabled={!isNew}
              onChange={(e) => setTypeOperation(e.target.value as TypeOperation)}
            >
              {TYPE_OPERATION_OPTIONS.map((o) => (
                <option key={o.value} value={o.value}>
                  {o.label}
                </option>
              ))}
            </select>
          </Field>
        </div>
        {!isNew && path?.latest_version && (
          <p className="text-xs text-slate-500">
            Version affichée : {path.latest_version.version_number}
            {path.latest_version.is_published
              ? ' (publiée, nouvelle version pour modifier)'
              : ' (brouillon)'}
          </p>
        )}
      </div>

      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-core-navy">Étapes</h2>
          <button type="button" onClick={addStep} className={btnSecondary}>
            <PlusIcon className="h-4 w-4" />
            Ajouter une étape
          </button>
        </div>

        {steps.map((step, index) => (
          <div key={step.clientKey} className={`${cardClass} space-y-4`}>
            <div className="flex flex-wrap items-start justify-between gap-3">
              <p className="text-sm font-semibold text-core-navy">Étape {index + 1}</p>
              <div className="flex items-center gap-1">
                <button
                  type="button"
                  onClick={() => moveStep(index, -1)}
                  disabled={index === 0}
                  className="p-2 text-slate-600 hover:bg-slate-100 rounded-lg disabled:opacity-30"
                  aria-label="Monter l’étape"
                  title="Monter"
                >
                  <ChevronUpIcon className="h-5 w-5" />
                </button>
                <button
                  type="button"
                  onClick={() => moveStep(index, 1)}
                  disabled={index === steps.length - 1}
                  className="p-2 text-slate-600 hover:bg-slate-100 rounded-lg disabled:opacity-30"
                  aria-label="Descendre l’étape"
                  title="Descendre"
                >
                  <ChevronDownIcon className="h-5 w-5" />
                </button>
                <button
                  type="button"
                  onClick={() => removeStep(index)}
                  disabled={steps.length <= 1}
                  className="p-2 text-rose-600 hover:bg-rose-50 rounded-lg disabled:opacity-30"
                  aria-label="Supprimer l’étape"
                >
                  <TrashIcon className="h-5 w-5" />
                </button>
              </div>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-12 gap-3">
              <Field label="Code" className="sm:col-span-3">
                <input
                  className={inputClass}
                  value={step.code}
                  onChange={(e) => updateStep(index, { code: e.target.value.toUpperCase() })}
                />
              </Field>
              <Field label="Libellé" className="sm:col-span-5">
                <input
                  className={inputClass}
                  value={step.nom}
                  onChange={(e) => updateStep(index, { nom: e.target.value })}
                />
              </Field>
              <Field label="Comportement" className="sm:col-span-4">
                <select
                  className={selectClass}
                  value={step.comportement}
                  onChange={(e) => updateStep(index, { comportement: e.target.value })}
                >
                  {STEP_BEHAVIORS.map((b) => (
                    <option key={b.value} value={b.value}>
                      {b.label}
                    </option>
                  ))}
                </select>
              </Field>
            </div>
            {(step.comportement === 'PESEE' || step.comportement === 'PESEE_VALIDATION') && (
              <p className="text-xs text-amber-800 bg-amber-50 border border-amber-100 rounded-lg px-3 py-2">
                Cette étape affichera automatiquement le composant de capture de poids à l’exécution.
              </p>
            )}
            <label className="inline-flex items-center gap-2 text-sm text-slate-700">
              <input
                type="checkbox"
                checked={step.obligatoire}
                onChange={(e) => updateStep(index, { obligatoire: e.target.checked })}
              />
              Étape obligatoire
            </label>
            <PathStepFieldEditor
              fields={step.fields}
              onChange={(fields) => updateStep(index, { fields })}
            />
          </div>
        ))}
      </div>

      <div className="flex flex-wrap gap-3 justify-between">
        <Link to="/administration/parcours" className={btnSecondary}>
          Retour
        </Link>
        {isNew ? (
          <button type="button" disabled={saving} onClick={create} className={btnPrimary}>
            {saving ? 'Enregistrement…' : 'Créer le parcours (brouillon)'}
          </button>
        ) : (
          <button type="button" disabled={saving} onClick={saveNewVersion} className={btnPrimary}>
            {saving ? 'Enregistrement…' : 'Enregistrer comme nouvelle version'}
          </button>
        )}
      </div>
    </PageShell>
  );
};

export default WeighingPathEditorPage;
