import apiClient from './api';

export interface Ville {
  nom: string;
  region: string;
  type: 'Ville' | 'Commune' | 'Capitale';
  population: string;
}

export interface VillesResponse {
  villes: Ville[];
  total: number;
  regions: string[];
  types: string[];
}

class VillesService {
  private static instance: VillesService;
  private cache: Ville[] | null = null;
  private cacheTimestamp: number = 0;
  private readonly CACHE_DURATION = 5 * 60 * 1000; // 5 minutes

  private constructor() {}

  public static getInstance(): VillesService {
    if (!VillesService.instance) {
      VillesService.instance = new VillesService();
    }
    return VillesService.instance;
  }

  /**
   * Récupère toutes les villes de la Côte d'Ivoire
   */
  async getAllVilles(): Promise<Ville[]> {
    // Vérifier le cache
    if (this.cache && Date.now() - this.cacheTimestamp < this.CACHE_DURATION) {
      return this.cache!;
    }

    try {
      const response = await apiClient.get('/villes-ci/');
      
      if (response.data && response.data.villes) {
        this.cache = response.data.villes;
        this.cacheTimestamp = Date.now();
        return response.data.villes;
      } else {
        throw new Error('Format de réponse invalide');
      }
    } catch (error) {
      console.error('Erreur lors de la récupération des villes:', error);
      throw new Error('Impossible de récupérer la liste des villes');
    }
  }

  /**
   * Récupère les villes par région
   */
  async getVillesByRegion(region: string): Promise<Ville[]> {
    const villes = await this.getAllVilles();
    return villes.filter(ville => ville.region === region);
  }

  /**
   * Récupère les villes par type
   */
  async getVillesByType(type: 'Ville' | 'Commune' | 'Capitale'): Promise<Ville[]> {
    const villes = await this.getAllVilles();
    return villes.filter(ville => ville.type === type);
  }

  /**
   * Recherche des villes par nom
   */
  async searchVilles(query: string): Promise<Ville[]> {
    const villes = await this.getAllVilles();
    const searchQuery = query.toLowerCase();
    
    return villes.filter(ville => 
      ville.nom.toLowerCase().includes(searchQuery) ||
      ville.region.toLowerCase().includes(searchQuery)
    );
  }

  /**
   * Récupère toutes les régions uniques
   */
  async getRegions(): Promise<string[]> {
    const villes = await this.getAllVilles();
    const regions = [...new Set(villes.map(ville => ville.region))];
    return regions.sort();
  }

  /**
   * Récupère toutes les villes principales (Villes et Capitale)
   */
  async getVillesPrincipales(): Promise<Ville[]> {
    const villes = await this.getAllVilles();
    return villes.filter(ville => ville.type === 'Ville' || ville.type === 'Capitale');
  }

  /**
   * Récupère les communes d'une région spécifique
   */
  async getCommunesByRegion(region: string): Promise<Ville[]> {
    const villes = await this.getAllVilles();
    return villes.filter(ville => ville.region === region && ville.type === 'Commune');
  }

  /**
   * Récupère les statistiques des villes
   */
  async getVillesStats(): Promise<{
    total: number;
    parRegion: Record<string, number>;
    parType: Record<string, number>;
  }> {
    const villes = await this.getAllVilles();
    
    const parRegion: Record<string, number> = {};
    const parType: Record<string, number> = {};
    
    villes.forEach(ville => {
      parRegion[ville.region] = (parRegion[ville.region] || 0) + 1;
      parType[ville.type] = (parType[ville.type] || 0) + 1;
    });
    
    return {
      total: villes.length,
      parRegion,
      parType
    };
  }

  /**
   * Vide le cache
   */
  clearCache(): void {
    this.cache = null;
    this.cacheTimestamp = 0;
  }

  /**
   * Récupère les options pour un select (format {value, label})
   */
  async getVillesOptions(): Promise<Array<{value: string, label: string}>> {
    const villes = await this.getAllVilles();
    return villes.map(ville => ({
      value: ville.nom,
      label: `${ville.nom} (${ville.region})`
    }));
  }

  /**
   * Récupère les options groupées par région
   */
  async getVillesOptionsGrouped(): Promise<Array<{label: string, options: Array<{value: string, label: string}>}>> {
    const villes = await this.getAllVilles();
    const regions = await this.getRegions();
    
    return regions.map(region => ({
      label: region,
      options: villes
        .filter(ville => ville.region === region)
        .map(ville => ({
          value: ville.nom,
          label: `${ville.nom} (${ville.type})`
        }))
    }));
  }
}

export default VillesService.getInstance();
