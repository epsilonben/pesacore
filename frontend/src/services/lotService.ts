import apiService from './api';

const BASE = '/weighing/api';

function unwrap<T>(response: { data: any }): T {
  const payload = response.data;
  if (payload && typeof payload === 'object' && 'data' in payload && 'success' in payload) {
    return payload.data as T;
  }
  return payload as T;
}

export type TypeOperation = 'RECEPTION' | 'TRANSFERT' | 'EXPEDITION' | 'VENTE' | 'EXPORT';

/** Affichage admin / filtres (valeurs API). UI formulaire : OPERATION_TYPE_SELECT_OPTIONS */
export const TYPE_OPERATION_OPTIONS: Array<{ value: TypeOperation; label: string }> = [
  { value: 'RECEPTION', label: 'Réception' },
  { value: 'TRANSFERT', label: 'Transfert' },
  { value: 'EXPEDITION', label: 'Expédition' },
  { value: 'VENTE', label: 'Vente' },
  { value: 'EXPORT', label: 'Export' },
];

export function typeOperationAllowsMultiLots(type?: string | null): boolean {
  return !!type && ['TRANSFERT', 'EXPEDITION', 'VENTE', 'EXPORT'].includes(type);
}

export interface Lot {
  id: string;
  code: string;
  statut: string;
  type_operation?: TypeOperation | string;
  produit?: number | null;
  produit_nom?: string | null;
  site?: number;
  site_nom?: string | null;
  fournisseur?: number | null;
  fournisseur_nom?: string | null;
  provenance?: string;
  quantite_initiale_kg?: string | number;
  quantite_disponible_kg?: string | number;
  notes?: string;
  created_at?: string;
  events?: Array<{ id: number; type_evenement: string; message: string; created_at: string }>;
  path_runs?: LotPathRun[];
  stocks_magasin?: Array<{
    id: number;
    magasin: number;
    magasin_nom?: string;
    quantite_disponible_kg: string | number;
    quantite_reservee_kg: string | number;
    quantite_en_transit_kg: string | number;
  }>;
}

export interface PathStepField {
  id?: number;
  code: string;
  label: string;
  field_type: string;
  obligatoire?: boolean;
  placeholder?: string;
  help_text?: string;
  config?: Record<string, unknown>;
  default_value?: string;
  ordre?: number;
}

export interface WeighingPath {
  id: string;
  code: string;
  nom: string;
  description?: string;
  type_operation?: TypeOperation | string;
  is_active: boolean;
  latest_version?: {
    id: number;
    version_number: number;
    is_published: boolean;
    steps?: Array<{
      id: number;
      code: string;
      nom: string;
      ordre: number;
      comportement: string;
      obligatoire?: boolean;
      fields?: PathStepField[];
    }>;
  };
}

export interface LotPathStepRun {
  id: number;
  step_code: string;
  step_nom: string;
  comportement: string;
  ordre: number;
  statut: string;
  observations?: string;
  validation_ok?: boolean | null;
  poids_tare_kg?: string | number | null;
  poids_brut_kg?: string | number | null;
  poids_net_kg?: string | number | null;
  ordre_pesee?: string;
  fields?: PathStepField[];
  metadata?: Record<string, unknown>;
}

export interface LotPathRunLot {
  id: number;
  lot: string;
  lot_code?: string;
  lot_statut?: string;
  ordre: number;
  quantite_declaree_kg?: string | number | null;
}

export interface LotPathRun {
  id: string;
  lot?: string;
  path_code?: string;
  path_nom?: string;
  type_operation?: string;
  statut: string;
  current_step_ordre: number;
  poids_net_final_kg?: string | number | null;
  step_runs?: LotPathStepRun[];
  run_lots?: LotPathRunLot[];
}

export interface MagasinTransfer {
  id: string;
  reference: string;
  statut: string;
  magasin_source: number;
  magasin_destination: number;
  magasin_source_nom?: string;
  magasin_destination_nom?: string;
  date_transfert: string;
  observations?: string;
  lignes?: Array<{ id: number; lot: string; lot_code?: string; quantite_kg: string | number }>;
}

export interface SalesDossier {
  id: string;
  numero: string;
  type_operation: 'VENTE' | 'EXPORTATION';
  statut: string;
  client?: number | null;
  client_nom?: string | null;
  produit?: number | null;
  produit_nom?: string | null;
  montant_total?: string | number;
  montant_net?: string | number;
  devise?: string;
  lignes?: Array<{
    id: number;
    lot: string;
    lot_code?: string;
    magasin: number;
    magasin_nom?: string;
    quantite_kg: string | number;
    montant_ligne: string | number;
  }>;
  etapes?: Array<{
    id: number;
    code: string;
    nom: string;
    ordre: number;
    statut: string;
    commentaires?: string;
  }>;
  factures?: Array<{ id: string; numero: string; montant_ttc: string | number }>;
}

class LotService {
  async listLots(params?: Record<string, unknown>) {
    const response = await apiService.get(`${BASE}/lots/`, { params });
    return response.data;
  }

  async getLot(id: string): Promise<Lot> {
    const response = await apiService.get(`${BASE}/lots/${id}/`);
    return unwrap<Lot>(response) || response.data;
  }

  async createLot(data: Record<string, unknown>): Promise<Lot> {
    const response = await apiService.post(`${BASE}/lots/`, data);
    return unwrap<Lot>(response);
  }

  async searchLots(q?: string): Promise<Lot[]> {
    const response = await apiService.get(`${BASE}/lots/searchable/`, { params: q ? { q } : undefined });
    return unwrap<Lot[]>(response) || [];
  }

  async miseEnMagasin(lotId: string, repartition: Array<{ magasin_id: number; quantite_kg: number | string }>, observations = '') {
    const response = await apiService.post(`${BASE}/lots/${lotId}/mise-en-magasin/`, { repartition, observations });
    return unwrap(response);
  }

  async startPath(lotId: string, pathId: string, lotIds?: string[]) {
    const payload: Record<string, unknown> = { path_id: pathId };
    if (lotIds?.length) payload.lot_ids = lotIds;
    const response = await apiService.post(`${BASE}/lots/${lotId}/start-path/`, payload);
    return unwrap(response);
  }

  async listPaths(params?: Record<string, unknown>) {
    const response = await apiService.get(`${BASE}/weighing-paths/`, { params });
    return response.data;
  }

  async getPath(id: string): Promise<WeighingPath> {
    const response = await apiService.get(`${BASE}/weighing-paths/${id}/`);
    return unwrap<WeighingPath>(response) || response.data;
  }

  async createPath(data: Record<string, unknown>): Promise<WeighingPath> {
    const response = await apiService.post(`${BASE}/weighing-paths/`, data);
    return unwrap<WeighingPath>(response);
  }

  async addPathVersion(pathId: string, steps: Array<Record<string, unknown>>) {
    const response = await apiService.post(`${BASE}/weighing-paths/${pathId}/add-version/`, { steps });
    return unwrap(response);
  }

  async publishPathVersion(pathId: string, versionId: number | string) {
    const response = await apiService.post(`${BASE}/weighing-paths/${pathId}/versions/${versionId}/publish/`);
    return unwrap(response);
  }

  async deletePath(pathId: string) {
    const response = await apiService.delete(`${BASE}/weighing-paths/${pathId}/`);
    return unwrap(response) ?? response.data;
  }

  async completeStep(stepId: number | string, data: Record<string, unknown> = {}) {
    const response = await apiService.post(`${BASE}/lot-path-runs/steps/${stepId}/complete/`, data);
    return unwrap(response);
  }

  async uploadStepDocument(params: {
    file: File;
    lotId?: string;
    stepRunId?: string | number;
    typeDocument?: string;
  }) {
    const form = new FormData();
    form.append('fichier', params.file);
    form.append('nom', params.file.name);
    form.append('owner_type', 'STEP');
    form.append('owner_id', String(params.stepRunId || params.lotId || ''));
    if (params.lotId) form.append('lot', params.lotId);
    if (params.stepRunId) form.append('step_run', String(params.stepRunId));
    if (params.typeDocument) form.append('type_document', params.typeDocument);
    const response = await apiService.post(`${BASE}/traceability-documents/`, form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return unwrap<{ id: string; nom: string }>(response) || response.data;
  }

  async listStockLots(params?: Record<string, unknown>) {
    const response = await apiService.get(`${BASE}/stocks-lot/`, { params });
    return response.data;
  }

  async stockSummary() {
    const response = await apiService.get(`${BASE}/stocks-lot/summary/`);
    return unwrap(response);
  }

  async listTransfers(params?: Record<string, unknown>) {
    const response = await apiService.get(`${BASE}/transferts-magasin/`, { params });
    return response.data;
  }

  async createTransfer(data: Record<string, unknown>): Promise<MagasinTransfer> {
    const response = await apiService.post(`${BASE}/transferts-magasin/`, data);
    return unwrap<MagasinTransfer>(response);
  }

  async transferAction(id: string, action: 'valider' | 'expedier' | 'receptionner' | 'annuler') {
    const response = await apiService.post(`${BASE}/transferts-magasin/${id}/${action}/`);
    return unwrap<MagasinTransfer>(response);
  }

  async listDossiers(params?: Record<string, unknown>) {
    const response = await apiService.get(`${BASE}/dossiers-vente/`, { params });
    return response.data;
  }

  async getDossier(id: string): Promise<SalesDossier> {
    const response = await apiService.get(`${BASE}/dossiers-vente/${id}/`);
    return unwrap<SalesDossier>(response) || response.data;
  }

  async createDossier(data: Record<string, unknown>): Promise<SalesDossier> {
    const response = await apiService.post(`${BASE}/dossiers-vente/`, data);
    return unwrap<SalesDossier>(response);
  }

  async dossierAction(id: string, action: 'valider' | 'confirmer' | 'annuler', body: Record<string, unknown> = {}) {
    const response = await apiService.post(`${BASE}/dossiers-vente/${id}/${action}/`, body);
    return unwrap(response);
  }

  async completeSalesStep(dossierId: string, stepId: number | string, commentaires = '') {
    const response = await apiService.post(`${BASE}/dossiers-vente/${dossierId}/etapes/${stepId}/complete/`, { commentaires });
    return unwrap(response);
  }

  async dashboard() {
    const response = await apiService.get(`${BASE}/traceability-dashboard/`);
    return unwrap(response);
  }
}

export const lotService = new LotService();
export default lotService;
