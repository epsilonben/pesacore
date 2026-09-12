/**
 * Hook pour récupérer des données avec filtrage contextuel automatique
 */

import { useState, useEffect, useCallback } from 'react';
import contextualApiService from '@/services/contextualApiService';
import { useContextFiltering } from '@/utils/contextFiltering';

interface UseContextualDataOptions {
  enabled?: boolean;
  refetchOnMount?: boolean;
  refetchInterval?: number;
}

interface UseContextualDataResult<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
  refetch: () => Promise<void>;
  context: ReturnType<typeof useContextFiltering>['context'];
}

/**
 * Hook pour récupérer des données avec filtrage contextuel
 */
export function useContextualData<T = any>(
  endpoint: string,
  params: Record<string, any> = {},
  options: UseContextualDataOptions = {}
): UseContextualDataResult<T> {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  
  const { context } = useContextFiltering();
  const { enabled = true, refetchOnMount = true, refetchInterval } = options;

  const fetchData = useCallback(async () => {
    if (!enabled) return;
    
    try {
      setLoading(true);
      setError(null);
      
      const result = await contextualApiService.get<T>(endpoint, params);
      setData(result);
    } catch (err: any) {
      setError(err.message || 'Erreur lors du chargement des données');
      console.error('Erreur useContextualData:', err);
    } finally {
      setLoading(false);
    }
  }, [endpoint, params, enabled]);

  // Chargement initial
  useEffect(() => {
    if (refetchOnMount) {
      fetchData();
    }
  }, [fetchData, refetchOnMount]);

  // Refetch automatique
  useEffect(() => {
    if (refetchInterval && enabled) {
      const interval = setInterval(fetchData, refetchInterval);
      return () => clearInterval(interval);
    }
  }, [fetchData, refetchInterval, enabled]);

  return {
    data,
    loading,
    error,
    refetch: fetchData,
    context
  };
}

/**
 * Hook pour récupérer des données paginées avec filtrage contextuel
 */
export function useContextualPaginatedData<T = any>(
  endpoint: string,
  page: number = 1,
  pageSize: number = 20,
  additionalParams: Record<string, any> = {},
  options: UseContextualDataOptions = {}
): UseContextualDataResult<{
  results: T[];
  count: number;
  next: string | null;
  previous: string | null;
  page: number;
  pageSize: number;
}> {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  
  const { context } = useContextFiltering();
  const { enabled = true, refetchOnMount = true, refetchInterval } = options;

  const fetchData = useCallback(async () => {
    if (!enabled) return;
    
    try {
      setLoading(true);
      setError(null);
      
      const result = await contextualApiService.getPaginated<T>(
        endpoint, 
        page, 
        pageSize, 
        additionalParams
      );
      setData(result);
    } catch (err: any) {
      setError(err.message || 'Erreur lors du chargement des données');
      console.error('Erreur useContextualPaginatedData:', err);
    } finally {
      setLoading(false);
    }
  }, [endpoint, page, pageSize, additionalParams, enabled]);

  useEffect(() => {
    if (refetchOnMount) {
      fetchData();
    }
  }, [fetchData, refetchOnMount]);

  useEffect(() => {
    if (refetchInterval && enabled) {
      const interval = setInterval(fetchData, refetchInterval);
      return () => clearInterval(interval);
    }
  }, [fetchData, refetchInterval, enabled]);

  return {
    data,
    loading,
    error,
    refetch: fetchData,
    context
  };
}

/**
 * Hook pour les statistiques avec filtrage contextuel
 */
export function useContextualStatistics(
  endpoint: string,
  params: Record<string, any> = {},
  options: UseContextualDataOptions = {}
) {
  return useContextualData(`/statistics/${endpoint}`, params, options);
}

/**
 * Hook pour les pesées avec filtrage contextuel
 */
export function useContextualWeighings(
  params: Record<string, any> = {},
  options: UseContextualDataOptions = {}
) {
  return useContextualPaginatedData('/weighing/weighings/', 1, 20, params, options);
}

/**
 * Hook pour le stock avec filtrage contextuel
 */
export function useContextualStock(
  params: Record<string, any> = {},
  options: UseContextualDataOptions = {}
) {
  return useContextualPaginatedData('/stock/items/', 1, 20, params, options);
}

/**
 * Hook pour les utilisateurs avec filtrage contextuel
 */
export function useContextualUsers(
  params: Record<string, any> = {},
  options: UseContextualDataOptions = {}
) {
  return useContextualPaginatedData('/administration/users/', 1, 20, params, options);
}

/**
 * Hook pour les sites avec filtrage contextuel
 */
export function useContextualSites(
  params: Record<string, any> = {},
  options: UseContextualDataOptions = {}
) {
  return useContextualPaginatedData('/sitesmgmt/sites/', 1, 20, params, options);
}

/**
 * Hook pour les tenants avec filtrage contextuel
 */
export function useContextualTenants(
  params: Record<string, any> = {},
  options: UseContextualDataOptions = {}
) {
  return useContextualPaginatedData('/platformmgmt/tenants/', 1, 20, params, options);
}
