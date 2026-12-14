import React, { useCallback, useEffect, useMemo, useState } from 'react';
import {
  PlusIcon,
  PencilIcon,
  PlayIcon,
  PauseIcon,
  LockClosedIcon,
  ArchiveBoxIcon,
  CalendarDaysIcon,
  MagnifyingGlassIcon,
  XMarkIcon,
} from '@heroicons/react/24/outline';
import campagneService from '@/services/campagneService';
import sitesService, { type Tenant as TenantOption } from '@/services/sites';
import { useTenant } from '@/contexts/TenantContext';
import { usePermissions } from '@/hooks/usePermissions';
import type { Campagne, CampagneCreate, StatutCampagne } from '@/types/weighing';

type SiteOption = { id: number; code: string; name: string; tenant_id?: number };

const STATUT_STYLES: Record<StatutCampagne, string> = {
  BROUILLON: 'bg-slate-100 text-slate-700',
  PLANIFIEE: 'bg-sky-100 text-sky-800',
  OUVERTE: 'bg-emerald-100 text-emerald-800',
  SUSPENDUE: 'bg-amber-100 text-amber-900',
  CLOTUREE: 'bg-rose-100 text-rose-800',
  ARCHIVEE: 'bg-zinc-200 text-zinc-600',
};

const emptyForm = (): CampagneCreate => {
  const year = new Date().getFullYear();
  return {
    code: `CAMP-${year}-${year + 1}`,
    nom: `Campagne ${year}/${year + 1}`,
    description: '',
    date_debut_prevue: `${year}-10-01`,
    date_fin_prevue: `${year + 1}-09-30`,
    tonnage_objectif_kg: null,
    notes: '',
    // Par défaut : tous les sites du tenant (liste masquée)
    multi_sites: false,
    tous_les_sites: true,
    sites_ids: [],
  };
};

function formatDate(value?: string | null) {
  if (!value) return '—';
  try {
    return new Date(value).toLocaleDateString('fr-FR');
  } catch {
    return value;
  }
}

function formatKg(value?: number | string | null) {
  if (value === null || value === undefined || value === '') return '—';
  const n = typeof value === 'string' ? parseFloat(value) : value;
  if (Number.isNaN(n)) return '—';
  return `${n.toLocaleString('fr-FR', { maximumFractionDigits: 0 })} kg`;
}

const CampaignManagement: React.FC = () => {
  const { activeTenant } = useTenant();
  const { isPlatformSuperAdmin, isPlatformAdmin } = usePermissions();
  const isPlatform = isPlatformSuperAdmin() || isPlatformAdmin();

  const [campagnes, setCampagnes] = useState<Campagne[]>([]);
  const [active, setActive] = useState<Campagne | null>(null);
  const [selected, setSelected] = useState<Campagne | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [search, setSearch] = useState('');
  const [filterStatut, setFilterStatut] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [editing, setEditing] = useState<Campagne | null>(null);
  const [form, setForm] = useState<CampagneCreate>(() => emptyForm());
  const [actionMotif, setActionMotif] = useState('');
  const [note, setNote] = useState('');
  const [busyId, setBusyId] = useState<number | null>(null);
  const [availableSites, setAvailableSites] = useState<SiteOption[]>([]);
  const [tenants, setTenants] = useState<TenantOption[]>([]);
  const [formTenantId, setFormTenantId] = useState<number | null>(activeTenant?.id ?? null);

  const loadSites = useCallback(async (tenantId?: number | null) => {
    try {
      const sites = await campagneService.getSitesDisponibles(tenantId || undefined);
      setAvailableSites(sites || []);
    } catch {
      setAvailableSites([]);
    }
  }, []);

  useEffect(() => {
    if (isPlatform) {
      sitesService.getTenants().then(setTenants).catch(() => setTenants([]));
    }
  }, [isPlatform]);

  useEffect(() => {
    if (!showForm || !form.multi_sites) return;
    const tid = isPlatform ? formTenantId : (activeTenant?.id ?? null);
    if (tid) loadSites(tid);
  }, [showForm, form.multi_sites, formTenantId, activeTenant?.id, isPlatform, loadSites]);

  const load = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const params: Record<string, unknown> = {
        page_size: 50,
        search: search || undefined,
        statut: filterStatut || undefined,
        scope: 'all',
      };
      if (isPlatform && formTenantId) {
        params.tenant = formTenantId;
      }
      const [listRes, activeRes] = await Promise.all([
        campagneService.list(params),
        campagneService.getActive(),
      ]);
      setCampagnes(listRes.results || []);
      const fromList = (listRes.results || []).find(
        (c) => c.statut === 'OUVERTE' || c.statut === 'SUSPENDUE'
      );
      setActive(activeRes || fromList || null);
      if (selected) {
        const refreshed = (listRes.results || []).find((c) => c.id === selected.id);
        if (refreshed) {
          const detail = await campagneService.get(refreshed.id);
          setSelected(detail);
        }
      }
    } catch (err: any) {
      setError(err?.response?.data?.message || err?.message || 'Erreur de chargement');
    } finally {
      setLoading(false);
    }
  }, [search, filterStatut, selected?.id, isPlatform, formTenantId]);

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [search, filterStatut]);

  const openCreate = () => {
    setEditing(null);
    const tid = activeTenant?.id ?? null;
    setFormTenantId(isPlatform ? null : tid);
    setForm({
      ...emptyForm(),
      // Non-plateforme : tenant implicite du compte
      tenant_id_write: isPlatform ? undefined : tid ?? undefined,
    });
    setShowForm(true);
  };

  const openEdit = (c: Campagne) => {
    setEditing(c);
    const siteIds = (c.sites_ids || c.sites_detail?.map((s) => s.id) || []) as number[];
    const selectSites = !c.tous_les_sites;
    setFormTenantId(c.tenant ?? activeTenant?.id ?? null);
    setForm({
      code: c.code,
      nom: c.nom,
      description: c.description || '',
      date_debut_prevue: c.date_debut_prevue,
      date_fin_prevue: c.date_fin_prevue,
      tonnage_objectif_kg: c.tonnage_objectif_kg
        ? Number(c.tonnage_objectif_kg)
        : null,
      notes: c.notes || '',
      multi_sites: selectSites,
      tous_les_sites: !selectSites,
      sites_ids: selectSites ? siteIds : [],
      tenant_id_write: isPlatform ? (c.tenant ?? undefined) : (activeTenant?.id ?? undefined),
    });
    setShowForm(true);
  };

  const toggleSite = (siteId: number) => {
    const current = form.sites_ids || [];
    const next = current.includes(siteId)
      ? current.filter((id) => id !== siteId)
      : [...current, siteId];
    setForm({ ...form, sites_ids: next, tous_les_sites: false, multi_sites: true });
  };

  const submitForm = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      setBusyId(-1);
      setError(null);

      const selectSites = !!form.multi_sites;
      if (selectSites && !(form.sites_ids?.length)) {
        setError('Sélectionnez au moins un site.');
        return;
      }
      if (isPlatform && !formTenantId) {
        setError('Sélectionnez une organisation.');
        return;
      }

      const payload: CampagneCreate = {
        ...form,
        multi_sites: selectSites,
        tous_les_sites: !selectSites,
        sites_ids: selectSites ? form.sites_ids : [],
        tenant_id_write: isPlatform
          ? formTenantId || undefined
          : activeTenant?.id || form.tenant_id_write || undefined,
      };
      if (editing) {
        await campagneService.update(editing.id, payload);
      } else {
        await campagneService.create(payload);
      }
      setShowForm(false);
      await load();
    } catch (err: any) {
      const data = err?.response?.data;
      setError(
        data?.message
        || (data?.errors && JSON.stringify(data.errors))
        || (typeof data === 'object' ? JSON.stringify(data) : null)
        || err?.message
      );
    } finally {
      setBusyId(null);
    }
  };

  const runAction = async (
    id: number,
    action: 'planifier' | 'ouvrir' | 'suspendre' | 'cloturer' | 'archiver'
  ) => {
    try {
      setBusyId(id);
      setError(null);
      if (action === 'planifier') await campagneService.planifier(id);
      if (action === 'ouvrir') await campagneService.ouvrir(id);
      if (action === 'suspendre') await campagneService.suspendre(id, actionMotif);
      if (action === 'cloturer') {
        if (!actionMotif.trim()) {
          setError('Un motif de clôture est obligatoire.');
          return;
        }
        await campagneService.cloturer(id, actionMotif);
      }
      if (action === 'archiver') await campagneService.archiver(id);
      setActionMotif('');
      await load();
      const detail = await campagneService.get(id);
      setSelected(detail);
    } catch (err: any) {
      setError(err?.response?.data?.message || err?.message || 'Action impossible');
    } finally {
      setBusyId(null);
    }
  };

  const addNote = async () => {
    if (!selected || !note.trim()) return;
    try {
      setBusyId(selected.id);
      await campagneService.ajouterNote(selected.id, note.trim());
      setNote('');
      const detail = await campagneService.get(selected.id);
      setSelected(detail);
    } catch (err: any) {
      setError(err?.response?.data?.message || err?.message);
    } finally {
      setBusyId(null);
    }
  };

  const selectCampaign = async (c: Campagne) => {
    try {
      const detail = await campagneService.get(c.id);
      setSelected(detail);
    } catch {
      setSelected(c);
    }
  };

  const stats = selected?.stats;
  const events = useMemo(
    () => selected?.evenements || [],
    [selected?.evenements]
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-core-navy tracking-tight">Campagnes</h1>
        </div>
        <button
          type="button"
          onClick={openCreate}
          className="inline-flex items-center gap-2 self-start rounded-lg bg-signal-teal px-4 py-2.5 text-sm font-medium text-white hover:bg-teal-600 transition-colors"
        >
          <PlusIcon className="h-5 w-5" />
          Nouvelle campagne
        </button>
      </div>

      {active && (
        <div className="rounded-xl border border-emerald-200 bg-emerald-50/80 px-4 py-3 flex flex-wrap items-center gap-3">
          <CalendarDaysIcon className="h-5 w-5 text-emerald-700" />
          <p className="text-sm font-medium text-emerald-900">
            {active.code} — {active.nom}
            <span className="font-normal text-emerald-800"> · {active.statut_display}</span>
          </p>
        </div>
      )}

      {!active && !loading && (
        <div className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-900">
          Aucune campagne ouverte.
        </div>
      )}

      {error && (
        <div className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800 flex justify-between gap-3">
          <span>{error}</span>
          <button type="button" onClick={() => setError(null)} className="shrink-0">
            <XMarkIcon className="h-4 w-4" />
          </button>
        </div>
      )}

      <div className="flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <MagnifyingGlassIcon className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Rechercher par code ou nom…"
            className="w-full rounded-lg border border-slate-200 pl-9 pr-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-signal-teal/40"
          />
        </div>
        <select
          value={filterStatut}
          onChange={(e) => setFilterStatut(e.target.value)}
          className="rounded-lg border border-slate-200 px-3 py-2 text-sm"
        >
          <option value="">Tous les statuts</option>
          {Object.keys(STATUT_STYLES).map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-5 gap-6">
        <div className="xl:col-span-3 space-y-3">
          {loading ? (
            <p className="text-sm text-slate-500 py-8 text-center">Chargement…</p>
          ) : campagnes.length === 0 ? (
            <p className="text-sm text-slate-500 py-8 text-center">Aucune campagne.</p>
          ) : (
            campagnes.map((c) => (
              <button
                key={c.id}
                type="button"
                onClick={() => selectCampaign(c)}
                className={`w-full text-left rounded-xl border px-4 py-3 transition-colors ${
                  selected?.id === c.id
                    ? 'border-signal-teal bg-teal-50/50'
                    : 'border-slate-200 bg-white hover:border-slate-300'
                }`}
              >
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <p className="font-medium text-core-navy">
                      {c.code}{' '}
                      <span className="font-normal text-slate-600">— {c.nom}</span>
                    </p>
                    <p className="text-xs text-slate-500 mt-1">
                      {formatDate(c.date_debut_prevue)} → {formatDate(c.date_fin_prevue)}
                      {` · ${c.perimetre || (c.tous_les_sites ? 'Tous les sites' : (c.sites_noms || []).join(', ') || 'Sites')}`}
                      {typeof c.pesees_count === 'number' ? ` · ${c.pesees_count} pesée(s)` : ''}
                    </p>
                  </div>
                  <span
                    className={`shrink-0 rounded-full px-2.5 py-0.5 text-xs font-medium ${
                      STATUT_STYLES[c.statut]
                    }`}
                  >
                    {c.statut_display}
                  </span>
                </div>
              </button>
            ))
          )}
        </div>

        <div className="xl:col-span-2">
          {!selected ? (
            <div className="rounded-xl border border-dashed border-slate-200 p-6 text-center text-sm text-slate-500">
              Sélectionnez une campagne.
            </div>
          ) : (
            <div className="rounded-xl border border-slate-200 bg-white p-5 space-y-5">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <h2 className="text-lg font-semibold text-core-navy">{selected.nom}</h2>
                  <p className="text-sm text-slate-500">{selected.code}</p>
                </div>
                <button
                  type="button"
                  onClick={() => openEdit(selected)}
                  disabled={['CLOTUREE', 'ARCHIVEE'].includes(selected.statut)}
                  className="p-2 rounded-lg text-slate-500 hover:bg-slate-100 disabled:opacity-40"
                  title="Modifier"
                >
                  <PencilIcon className="h-4 w-4" />
                </button>
              </div>

              {selected.description && (
                <p className="text-sm text-slate-600">{selected.description}</p>
              )}

              <p className="text-sm text-slate-600">
                <span className="text-slate-500">Périmètre :</span>{' '}
                <span className="font-medium text-core-navy">
                  {selected.perimetre || '—'}
                </span>
              </p>

              <dl className="grid grid-cols-2 gap-3 text-sm">
                <div>
                  <dt className="text-slate-500">Objectif</dt>
                  <dd className="font-medium">{formatKg(selected.tonnage_objectif_kg)}</dd>
                </div>
                <div>
                  <dt className="text-slate-500">Poids net cumulé</dt>
                  <dd className="font-medium">{formatKg(stats?.poids_net_total)}</dd>
                </div>
                <div>
                  <dt className="text-slate-500">Pesées</dt>
                  <dd className="font-medium">
                    {stats?.total ?? 0} ({stats?.en_cours ?? 0} en cours)
                  </dd>
                </div>
                <div>
                  <dt className="text-slate-500">Avancement</dt>
                  <dd className="font-medium">
                    {stats?.taux_objectif_pct != null
                      ? `${stats.taux_objectif_pct} %`
                      : '—'}
                  </dd>
                </div>
              </dl>

              {(selected.statut === 'OUVERTE' ||
                selected.statut === 'SUSPENDUE' ||
                selected.statut === 'PLANIFIEE') && (
                <div>
                  <label className="block text-xs font-medium text-slate-500 mb-1">
                    Motif (suspension / clôture)
                  </label>
                  <textarea
                    value={actionMotif}
                    onChange={(e) => setActionMotif(e.target.value)}
                    rows={2}
                    className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm"
                    placeholder="Ex. Fin de saison, intempéries…"
                  />
                </div>
              )}

              <div className="flex flex-wrap gap-2">
                {['BROUILLON'].includes(selected.statut) && (
                  <ActionBtn
                    busy={busyId === selected.id}
                    onClick={() => runAction(selected.id, 'planifier')}
                    icon={CalendarDaysIcon}
                    label="Planifier"
                  />
                )}
                {['BROUILLON', 'PLANIFIEE', 'SUSPENDUE'].includes(selected.statut) && (
                  <ActionBtn
                    busy={busyId === selected.id}
                    onClick={() => runAction(selected.id, 'ouvrir')}
                    icon={PlayIcon}
                    label={selected.statut === 'SUSPENDUE' ? 'Réouvrir' : 'Ouvrir'}
                    primary
                  />
                )}
                {selected.statut === 'OUVERTE' && (
                  <ActionBtn
                    busy={busyId === selected.id}
                    onClick={() => runAction(selected.id, 'suspendre')}
                    icon={PauseIcon}
                    label="Suspendre"
                  />
                )}
                {['OUVERTE', 'SUSPENDUE', 'PLANIFIEE'].includes(selected.statut) && (
                  <ActionBtn
                    busy={busyId === selected.id}
                    onClick={() => runAction(selected.id, 'cloturer')}
                    icon={LockClosedIcon}
                    label="Clôturer"
                    danger
                  />
                )}
                {selected.statut === 'CLOTUREE' && (
                  <ActionBtn
                    busy={busyId === selected.id}
                    onClick={() => runAction(selected.id, 'archiver')}
                    icon={ArchiveBoxIcon}
                    label="Archiver"
                  />
                )}
              </div>

              <div>
                <h3 className="text-sm font-medium text-core-navy mb-2">Étape / journal</h3>
                <div className="flex gap-2 mb-3">
                  <input
                    value={note}
                    onChange={(e) => setNote(e.target.value)}
                    placeholder="Ajouter une note d'étape…"
                    className="flex-1 rounded-lg border border-slate-200 px-3 py-2 text-sm"
                  />
                  <button
                    type="button"
                    onClick={addNote}
                    className="rounded-lg bg-core-navy px-3 py-2 text-sm text-white hover:bg-core-navy/90"
                  >
                    Noter
                  </button>
                </div>
                <ul className="max-h-64 overflow-y-auto space-y-2">
                  {events.length === 0 && (
                    <li className="text-xs text-slate-400">Aucun événement.</li>
                  )}
                  {events.map((ev) => (
                    <li
                      key={ev.id}
                      className="rounded-lg bg-slate-50 px-3 py-2 text-xs border border-slate-100"
                    >
                      <div className="flex justify-between gap-2 text-slate-500">
                        <span className="font-medium text-slate-700">
                          {ev.type_evenement_display}
                        </span>
                        <span>{formatDate(ev.created_at)}</span>
                      </div>
                      <p className="mt-0.5 text-slate-700">{ev.message}</p>
                      {ev.auteur_nom && (
                        <p className="mt-0.5 text-slate-400">par {ev.auteur_nom}</p>
                      )}
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          )}
        </div>
      </div>

      {showForm && (
        <div
          className="fixed inset-0 z-[100] flex items-center justify-center bg-black/40 p-4"
          onClick={() => setShowForm(false)}
        >
          <form
            onSubmit={submitForm}
            onClick={(e) => e.stopPropagation()}
            className="w-full max-w-lg rounded-2xl bg-white p-6 shadow-xl space-y-4"
          >
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold text-core-navy">
                {editing ? 'Modifier la campagne' : 'Nouvelle campagne'}
              </h2>
              <button type="button" onClick={() => setShowForm(false)}>
                <XMarkIcon className="h-5 w-5 text-slate-400" />
              </button>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <Field label="Code">
                <input
                  required
                  value={form.code}
                  onChange={(e) => setForm({ ...form, code: e.target.value })}
                  className="field"
                  disabled={!!editing}
                />
              </Field>
              <Field label="Nom">
                <input
                  required
                  value={form.nom}
                  onChange={(e) => setForm({ ...form, nom: e.target.value })}
                  className="field"
                />
              </Field>
              <Field label="Début prévu">
                <input
                  type="date"
                  required
                  value={form.date_debut_prevue}
                  onChange={(e) => setForm({ ...form, date_debut_prevue: e.target.value })}
                  className="field"
                />
              </Field>
              <Field label="Fin prévue">
                <input
                  type="date"
                  required
                  value={form.date_fin_prevue}
                  onChange={(e) => setForm({ ...form, date_fin_prevue: e.target.value })}
                  className="field"
                />
              </Field>
              <Field label="Objectif (kg)">
                <input
                  type="number"
                  min={0}
                  value={form.tonnage_objectif_kg ?? ''}
                  onChange={(e) =>
                    setForm({
                      ...form,
                      tonnage_objectif_kg: e.target.value
                        ? Number(e.target.value)
                        : null,
                    })
                  }
                  className="field"
                />
              </Field>
              <div className="sm:col-span-2 space-y-3">
                {isPlatform && (
                  <Field label="Organisation">
                    <select
                      className="field"
                      value={formTenantId ?? ''}
                      onChange={(e) => {
                        const tid = e.target.value ? Number(e.target.value) : null;
                        setFormTenantId(tid);
                        setForm({
                          ...form,
                          tenant_id_write: tid ?? undefined,
                          sites_ids: [],
                        });
                      }}
                      required
                    >
                      <option value="">Choisir…</option>
                      {tenants.map((t) => (
                        <option key={t.id} value={t.id}>
                          {t.name} ({t.code})
                        </option>
                      ))}
                    </select>
                  </Field>
                )}

                <div>
                  <label className="flex items-center gap-2 text-sm text-slate-700">
                    <input
                      type="checkbox"
                      checked={!!form.multi_sites}
                      onChange={(e) => {
                        const selectSites = e.target.checked;
                        setForm({
                          ...form,
                          multi_sites: selectSites,
                          tous_les_sites: !selectSites,
                          sites_ids: selectSites ? form.sites_ids || [] : [],
                        });
                      }}
                    />
                    Sélectionner des sites
                  </label>
                  {!form.multi_sites && (
                    <p className="mt-1 text-xs text-slate-400">
                      Tous les sites du tenant seront concernés.
                    </p>
                  )}
                </div>

                {form.multi_sites && (
                  <div className="max-h-44 overflow-y-auto rounded-lg border border-slate-200 p-2 space-y-1">
                    {availableSites.length === 0 ? (
                      <p className="text-xs text-slate-400 px-1 py-2">
                        Aucun site disponible.
                      </p>
                    ) : (
                      availableSites.map((s) => {
                        const checked = (form.sites_ids || []).includes(s.id);
                        return (
                          <label
                            key={s.id}
                            className="flex items-center gap-2 rounded px-2 py-1.5 text-sm hover:bg-slate-50 cursor-pointer"
                          >
                            <input
                              type="checkbox"
                              checked={checked}
                              onChange={() => toggleSite(s.id)}
                            />
                            <span className="text-slate-800">
                              {s.name}{' '}
                              <span className="text-slate-400">({s.code})</span>
                            </span>
                          </label>
                        );
                      })
                    )}
                  </div>
                )}
              </div>
            </div>
            <Field label="Notes">
              <textarea
                value={form.notes || ''}
                onChange={(e) => setForm({ ...form, notes: e.target.value })}
                rows={2}
                className="field"
              />
            </Field>
            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setShowForm(false)}
                className="rounded-lg px-4 py-2 text-sm text-slate-600 hover:bg-slate-100"
              >
                Annuler
              </button>
              <button
                type="submit"
                disabled={busyId === -1}
                className="rounded-lg bg-signal-teal px-4 py-2 text-sm font-medium text-white hover:bg-teal-600 disabled:opacity-50"
              >
                {editing ? 'Enregistrer' : 'Créer'}
              </button>
            </div>
          </form>
          <style>{`
            .field {
              width: 100%;
              border-radius: 0.5rem;
              border: 1px solid #e2e8f0;
              padding: 0.5rem 0.75rem;
              font-size: 0.875rem;
            }
            .field:focus {
              outline: none;
              box-shadow: 0 0 0 2px rgba(19, 184, 166, 0.35);
            }
          `}</style>
        </div>
      )}
    </div>
  );
};

const Field: React.FC<{ label: string; children: React.ReactNode }> = ({
  label,
  children,
}) => (
  <label className="block text-xs font-medium text-slate-500 space-y-1">
    <span>{label}</span>
    {children}
  </label>
);

const ActionBtn: React.FC<{
  label: string;
  onClick: () => void;
  icon: React.ComponentType<React.SVGProps<SVGSVGElement>>;
  busy?: boolean;
  primary?: boolean;
  danger?: boolean;
}> = ({ label, onClick, icon: Icon, busy, primary, danger }) => (
  <button
    type="button"
    disabled={busy}
    onClick={onClick}
    className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium disabled:opacity-50 ${
      primary
        ? 'bg-signal-teal text-white hover:bg-teal-600'
        : danger
          ? 'bg-rose-600 text-white hover:bg-rose-700'
          : 'bg-slate-100 text-slate-800 hover:bg-slate-200'
    }`}
  >
    <Icon className="h-3.5 w-3.5" />
    {label}
  </button>
);

export default CampaignManagement;
