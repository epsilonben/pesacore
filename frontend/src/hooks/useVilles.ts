import { useState, useEffect, useCallback } from 'react';
import villesService, { Ville } from '@/services/villesService';

interface UseVillesOptions {
  filterByRegion?: string;
  filterByType?: 'Ville' | 'Commune' | 'Capitale';
  autoLoad?: boolean;
}

interface UseVillesReturn {
  villes: Ville[];
  regions: string[];
  loading: boolean;
  error: string | null;
  refresh: () => Promise<void>;
  searchVilles: (query: string) => Promise<Ville[]>;
  getVillesByRegion: (region: string) => Promise<Ville[]>;
  getVillesByType: (type: 'Ville' | 'Commune' | 'Capitale') => Promise<Ville[]>;
  getVillesPrincipales: () => Promise<Ville[]>;
  getVillesOptions: () => Promise<Array<{value: string, label: string}>>;
  getVillesOptionsGrouped: () => Promise<Array<{label: string, options: Array<{value: string, label: string}>}>>;
  clearCache: () => void;
}

export const useVilles = (options: UseVillesOptions = {}): UseVillesReturn => {
  const {
    filterByRegion,
    filterByType,
    autoLoad = true
  } = options;

  const [villes, setVilles] = useState<Ville[]>([]);
  const [regions, setRegions] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadVilles = useCallback(async () => {
    setLoading(true);
    setError(null);
    
    try {
      let villesData: Ville[];
      
      if (filterByRegion && filterByType) {
        // Filtrer par région et type
        const villesByRegion = await villesService.getVillesByRegion(filterByRegion);
        villesData = villesByRegion.filter(ville => ville.type === filterByType);
      } else if (filterByRegion) {
        // Filtrer par région seulement
        villesData = await villesService.getVillesByRegion(filterByRegion);
      } else if (filterByType) {
        // Filtrer par type seulement
        villesData = await villesService.getVillesByType(filterByType);
      } else {
        // Toutes les villes
        villesData = await villesService.getAllVilles();
      }
      
      setVilles(villesData);
      
      // Charger les régions si pas de filtre par région
      if (!filterByRegion) {
        const regionsData = await villesService.getRegions();
        setRegions(regionsData);
      }
    } catch (err) {
      console.error('Erreur lors du chargement des villes:', err);
      setError('Impossible de charger la liste des villes');
    } finally {
      setLoading(false);
    }
  }, [filterByRegion, filterByType]);

  const refresh = useCallback(async () => {
    villesService.clearCache();
    await loadVilles();
  }, [loadVilles]);

  const searchVilles = useCallback(async (query: string): Promise<Ville[]> => {
    try {
      return await villesService.searchVilles(query);
    } catch (err) {
      console.error('Erreur lors de la recherche des villes:', err);
      return [];
    }
  }, []);

  const getVillesByRegion = useCallback(async (region: string): Promise<Ville[]> => {
    try {
      return await villesService.getVillesByRegion(region);
    } catch (err) {
      console.error('Erreur lors de la récupération des villes par région:', err);
      return [];
    }
  }, []);

  const getVillesByType = useCallback(async (type: 'Ville' | 'Commune' | 'Capitale'): Promise<Ville[]> => {
    try {
      return await villesService.getVillesByType(type);
    } catch (err) {
      console.error('Erreur lors de la récupération des villes par type:', err);
      return [];
    }
  }, []);

  const getVillesPrincipales = useCallback(async (): Promise<Ville[]> => {
    try {
      return await villesService.getVillesPrincipales();
    } catch (err) {
      console.error('Erreur lors de la récupération des villes principales:', err);
      return [];
    }
  }, []);

  const getVillesOptions = useCallback(async (): Promise<Array<{value: string, label: string}>> => {
    try {
      return await villesService.getVillesOptions();
    } catch (err) {
      console.error('Erreur lors de la récupération des options de villes:', err);
      return [];
    }
  }, []);

  const getVillesOptionsGrouped = useCallback(async (): Promise<Array<{label: string, options: Array<{value: string, label: string}>}>> => {
    try {
      return await villesService.getVillesOptionsGrouped();
    } catch (err) {
      console.error('Erreur lors de la récupération des options groupées de villes:', err);
      return [];
    }
  }, []);

  const clearCache = useCallback(() => {
    villesService.clearCache();
  }, []);

  // Charger les villes au montage si autoLoad est activé
  useEffect(() => {
    if (autoLoad) {
      loadVilles();
    }
  }, [loadVilles, autoLoad]);

  return {
    villes,
    regions,
    loading,
    error,
    refresh,
    searchVilles,
    getVillesByRegion,
    getVillesByType,
    getVillesPrincipales,
    getVillesOptions,
    getVillesOptionsGrouped,
    clearCache
  };
};

export default useVilles;
