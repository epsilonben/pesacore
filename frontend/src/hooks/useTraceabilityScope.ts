import { useCallback, useEffect, useMemo, useState } from 'react';
import campagneService from '@/services/campagneService';
import sitesService, { type Tenant } from '@/services/sites';
import { useTenant } from '@/contexts/TenantContext';
import { usePermissions } from '@/hooks/usePermissions';

export type TraceabilitySiteOption = { id: number; code: string; name: string };

export function useTraceabilityScope(options?: { siteOptional?: boolean }) {
  const { activeTenant, activeSite, availableSites } = useTenant();
  const { isPlatformSuperAdmin, isPlatformAdmin, hasPlatformRights } = usePermissions();
  const isPlatform =
    isPlatformSuperAdmin() || isPlatformAdmin() || hasPlatformRights();

  const [formTenantId, setFormTenantId] = useState<number | null>(null);
  const [formSiteId, setFormSiteId] = useState<number | null>(null);
  const [tenants, setTenants] = useState<Tenant[]>([]);
  const [platformSites, setPlatformSites] = useState<TraceabilitySiteOption[]>([]);

  useEffect(() => {
    if (isPlatform) {
      sitesService.getTenants().then(setTenants).catch(() => setTenants([]));
    }
  }, [isPlatform]);

  useEffect(() => {
    if (!isPlatform) {
      if (activeSite?.id) {
        setFormSiteId(activeSite.id);
      }
      return;
    }
    if (!formTenantId) {
      setPlatformSites([]);
      setFormSiteId(null);
      return;
    }
    campagneService
      .getSitesDisponibles(formTenantId)
      .then((sites) => setPlatformSites(sites || []))
      .catch(() => setPlatformSites([]));
  }, [isPlatform, formTenantId, activeSite?.id]);

  const siteChoices = useMemo((): TraceabilitySiteOption[] => {
    if (isPlatform) {
      return platformSites;
    }
    return availableSites
      .filter((s) => s?.id && s.code && s.name)
      .map((s) => ({ id: s.id, code: s.code, name: s.name }));
  }, [isPlatform, platformSites, availableSites]);

  const tenantIdForApi = useCallback((): number | null => {
    if (isPlatform) {
      return formTenantId;
    }
    return activeTenant?.id ?? null;
  }, [isPlatform, formTenantId, activeTenant?.id]);

  const siteIdForApi = useCallback((): number | null => formSiteId, [formSiteId]);

  const validateScope = useCallback((): string | null => {
    if (isPlatform && !formTenantId) {
      return 'Sélectionnez une organisation.';
    }
    if (!isPlatform && !activeTenant?.id) {
      return 'Aucune organisation active. Sélectionnez un site dans le menu principal.';
    }
    if (!options?.siteOptional && !formSiteId) {
      return 'Sélectionnez un site.';
    }
    return null;
  }, [isPlatform, formTenantId, activeTenant?.id, formSiteId, options?.siteOptional]);

  const scopePayload = useCallback(() => {
    const payload: Record<string, number> = {};
    const tid = tenantIdForApi();
    const sid = siteIdForApi();
    if (isPlatform && tid) {
      payload.tenant_id = tid;
    }
    if (sid) {
      payload.site_id = sid;
    }
    return payload;
  }, [isPlatform, tenantIdForApi, siteIdForApi]);

  return {
    isPlatform,
    tenants,
    siteChoices,
    formTenantId,
    setFormTenantId,
    formSiteId,
    setFormSiteId,
    activeTenant,
    activeSite,
    tenantIdForApi,
    siteIdForApi,
    validateScope,
    scopePayload,
  };
}