import { ApiResponse } from '@/types/api';

export interface PbSetting {
  id: number;
  setting_name: string;
  setting_value: string;
  json_value: any;
  autoload: boolean;
  created_at: string;
  updated_at: string;
}

export interface SettingsByTab {
  tab: string;
  settings: Record<string, any>;
}

export interface BulkSaveRequest {
  settings: Record<string, any>;
}

export interface SaveTabRequest {
  tab: string;
  settings: Record<string, any>;
}

class SettingsService {
  private baseUrl = (import.meta as any).env?.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

  /**
   * Récupère tous les paramètres
   */
  async getSettings(params?: {
    autoload?: boolean;
    prefix?: string;
  }): Promise<ApiResponse<PbSetting[]>> {
    try {
      const queryParams = new URLSearchParams();
      if (params?.autoload !== undefined) {
        queryParams.append('autoload', params.autoload.toString());
      }
      if (params?.prefix) {
        queryParams.append('prefix', params.prefix);
      }

      const url = `${this.baseUrl}/settings/settings/${queryParams.toString() ? `?${queryParams.toString()}` : ''}`;
      
      const response = await fetch(url, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        },
      });

      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.message || `Erreur HTTP ${response.status}`);
      }

      return {
        success: true,
        data: data,
        message: 'Paramètres récupérés avec succès'
      };
    } catch (error) {
      return {
        success: false,
        data: undefined,
        message: error instanceof Error ? error.message : 'Erreur inconnue'
      };
    }
  }

  /**
   * Récupère un paramètre par son nom
   */
  async getSetting(settingName: string): Promise<ApiResponse<PbSetting>> {
    try {
      const url = `${this.baseUrl}/settings/settings/${settingName}/`;
      
      const response = await fetch(url, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        },
      });

      const data = await response.json();
      
      if (!response.ok) {
        // Si le paramètre n'existe pas (404), retourner null au lieu de lever une erreur
        if (response.status === 404) {
          return {
            success: true,
            data: undefined,
            message: 'Paramètre non trouvé'
          };
        }
        throw new Error(data.error || `Erreur HTTP ${response.status}`);
      }

      return {
        success: true,
        data: data,
        message: 'Paramètre récupéré avec succès'
      };
    } catch (error) {
      console.error('❌ getSetting: Erreur =', error);
      return {
        success: false,
        data: undefined,
        message: error instanceof Error ? error.message : 'Erreur inconnue'
      };
    }
  }

  /**
   * Récupère les paramètres d'un onglet spécifique
   */
  async getSettingsByTab(tab: string): Promise<ApiResponse<SettingsByTab>> {
    try {
      const url = `${this.baseUrl}/settings/settings/by-tab/?tab=${encodeURIComponent(tab)}`;
      
      const response = await fetch(url, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        },
      });

      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.error || `Erreur HTTP ${response.status}`);
      }

      return {
        success: true,
        data: data,
        message: 'Paramètres de l\'onglet récupérés avec succès'
      };
    } catch (error) {
      console.error('❌ getSettingsByTab: Erreur =', error);
      return {
        success: false,
        data: undefined,
        message: error instanceof Error ? error.message : 'Erreur inconnue'
      };
    }
  }

  /**
   * Sauvegarde plusieurs paramètres en une seule fois
   */
  async bulkSaveSettings(request: BulkSaveRequest): Promise<ApiResponse<any>> {
    try {
      const url = `${this.baseUrl}/settings/settings/bulk_save/`;
      
      const response = await fetch(url, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        },
        body: JSON.stringify(request),
      });

      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.error || `Erreur HTTP ${response.status}`);
      }

      return {
        success: true,
        data: data,
        message: data.message || 'Paramètres sauvegardés avec succès'
      };
    } catch (error) {
      return {
        success: false,
        data: undefined,
        message: error instanceof Error ? error.message : 'Erreur inconnue'
      };
    }
  }

  /**
   * Sauvegarde les paramètres d'un onglet spécifique
   */
  async saveTabSettings(request: SaveTabRequest): Promise<ApiResponse<any>> {
    try {
      const url = `${this.baseUrl}/settings/settings/save-tab/`;
      const response = await fetch(url, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        },
        body: JSON.stringify(request),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || `Erreur HTTP ${response.status}`);
      }

      return {
        success: true,
        data: data,
        message: data.message || 'Paramètres de l\'onglet sauvegardés avec succès'
      };
    } catch (error) {
      return {
        success: false,
        data: undefined,
        message: error instanceof Error ? error.message : 'Erreur inconnue'
      };
    }
  }

  /**
   * Met à jour un paramètre existant
   */
  async updateSetting(settingName: string, settingData: Partial<PbSetting>): Promise<ApiResponse<PbSetting>> {
    try {
      const url = `${this.baseUrl}/settings/settings/${settingName}/`;
      
      const response = await fetch(url, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        },
        body: JSON.stringify(settingData),
      });

      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.error || `Erreur HTTP ${response.status}`);
      }

      return {
        success: true,
        data: data,
        message: 'Paramètre mis à jour avec succès'
      };
    } catch (error) {
      console.error('❌ updateSetting: Erreur =', error);
      return {
        success: false,
        data: undefined,
        message: error instanceof Error ? error.message : 'Erreur inconnue'
      };
    }
  }

  /**
   * Supprime un paramètre
   */
  async deleteSetting(settingName: string): Promise<ApiResponse<any>> {
    try {
      const url = `${this.baseUrl}/settings/settings/${settingName}/`;
      
      const response = await fetch(url, {
        method: 'DELETE',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        },
      });

      if (response.status === 204) {
        return {
          success: true,
          data: undefined,
          message: 'Paramètre supprimé avec succès'
        };
      }

      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.error || `Erreur HTTP ${response.status}`);
      }

      return {
        success: true,
        data: data,
        message: data.message || 'Paramètre supprimé avec succès'
      };
    } catch (error) {
      console.error('❌ deleteSetting: Erreur =', error);
      return {
        success: false,
        data: undefined,
        message: error instanceof Error ? error.message : 'Erreur inconnue'
      };
    }
  }
}

export default new SettingsService();
