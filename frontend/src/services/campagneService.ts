import apiService from './api';
import type {
  Campagne,
  CampagneCreate,
  CampagneEvenement,
  CampagneStats,
  ApiResponse,
  PaginatedResponse,
} from '../types/weighing';

const BASE = '/weighing/api/campagnes';

function unwrap<T>(response: { data: any }): T {
  const payload = response.data;
  if (payload && typeof payload === 'object' && 'data' in payload && 'success' in payload) {
    return payload.data as T;
  }
  return payload as T;
}

class CampagneService {
  async list(params?: Record<string, unknown>): Promise<PaginatedResponse<Campagne>> {
    const response = await apiService.get(`${BASE}/`, { params });
    return response.data;
  }

  async get(id: number): Promise<Campagne> {
    const response = await apiService.get(`${BASE}/${id}/`);
    return response.data;
  }

  async create(data: CampagneCreate): Promise<Campagne> {
    const response = await apiService.post(`${BASE}/`, data);
    return response.data;
  }

  async update(id: number, data: Partial<CampagneCreate>): Promise<Campagne> {
    const response = await apiService.patch(`${BASE}/${id}/`, data);
    return response.data;
  }

  async remove(id: number): Promise<void> {
    await apiService.delete(`${BASE}/${id}/`);
  }

  async getActive(): Promise<Campagne | null> {
    const response = await apiService.get(`${BASE}/active/`);
    return unwrap<Campagne | null>(response);
  }

  async getSitesDisponibles(tenantId?: number): Promise<Array<{ id: number; code: string; name: string; tenant_id: number }>> {
    const response = await apiService.get(`${BASE}/sites_disponibles/`, {
      params: tenantId ? { tenant: tenantId } : undefined,
    });
    return unwrap(response) || [];
  }

  async planifier(id: number): Promise<Campagne> {
    const response = await apiService.post(`${BASE}/${id}/planifier/`);
    return unwrap<Campagne>(response);
  }

  async ouvrir(id: number, forcer = false): Promise<Campagne> {
    const response = await apiService.post(`${BASE}/${id}/ouvrir/`, { forcer });
    return unwrap<Campagne>(response);
  }

  async suspendre(id: number, motif = ''): Promise<Campagne> {
    const response = await apiService.post(`${BASE}/${id}/suspendre/`, { motif });
    return unwrap<Campagne>(response);
  }

  async cloturer(id: number, motif: string, forcer = false): Promise<Campagne> {
    const response = await apiService.post(`${BASE}/${id}/cloturer/`, { motif, forcer });
    return unwrap<Campagne>(response);
  }

  async archiver(id: number): Promise<Campagne> {
    const response = await apiService.post(`${BASE}/${id}/archiver/`);
    return unwrap<Campagne>(response);
  }

  async statistiques(id: number): Promise<CampagneStats> {
    const response = await apiService.get(`${BASE}/${id}/statistiques/`);
    return unwrap<CampagneStats>(response);
  }

  async ajouterNote(id: number, message: string): Promise<CampagneEvenement> {
    const response = await apiService.post(`${BASE}/${id}/ajouter_note/`, { message });
    return unwrap<CampagneEvenement>(response);
  }

  /** Libellé ticket : code campagne ou année calendaire en secours. */
  formatTicketLabel(campagne?: Pick<Campagne, 'code' | 'nom'> | null, fallbackYear?: string): string {
    if (campagne?.code) {
      return campagne.nom ? `${campagne.code} — ${campagne.nom}` : campagne.code;
    }
    return fallbackYear || new Date().getFullYear().toString();
  }
}

const campagneService = new CampagneService();
export default campagneService;
export type { ApiResponse };
