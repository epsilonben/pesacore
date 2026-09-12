/**
 * Service API avec filtrage contextuel automatique
 */

import api from './api';
import { getApiFilterParams, getContextHeaders } from '@/utils/contextFiltering';

class ContextualApiService {
  /**
   * Effectue une requête GET avec filtrage contextuel automatique
   */
  async get<T = any>(url: string, params: Record<string, any> = {}): Promise<T> {
    // Ajouter les paramètres de filtrage contextuel
    const contextParams = getApiFilterParams();
    const mergedParams = { ...params, ...contextParams };
    
    // Ajouter les headers de contexte
    const contextHeaders = getContextHeaders();
    
    // Construire l'URL avec les paramètres
    const queryString = new URLSearchParams(mergedParams).toString();
    const fullUrl = queryString ? `${url}?${queryString}` : url;
    
    const response = await api.get(fullUrl, {
      headers: contextHeaders
    });
    
    return response.data;
  }

  /**
   * Effectue une requête POST avec filtrage contextuel automatique
   */
  async post<T = any>(url: string, data: any = {}, params: Record<string, any> = {}): Promise<T> {
    const contextParams = getApiFilterParams();
    const mergedParams = { ...params, ...contextParams };
    const contextHeaders = getContextHeaders();
    
    const queryString = new URLSearchParams(mergedParams).toString();
    const fullUrl = queryString ? `${url}?${queryString}` : url;
    
    const response = await api.post(fullUrl, data, {
      headers: contextHeaders
    });
    
    return response.data;
  }

  /**
   * Effectue une requête PUT avec filtrage contextuel automatique
   */
  async put<T = any>(url: string, data: any = {}, params: Record<string, any> = {}): Promise<T> {
    const contextParams = getApiFilterParams();
    const mergedParams = { ...params, ...contextParams };
    const contextHeaders = getContextHeaders();
    
    const queryString = new URLSearchParams(mergedParams).toString();
    const fullUrl = queryString ? `${url}?${queryString}` : url;
    
    const response = await api.put(fullUrl, data, {
      headers: contextHeaders
    });
    
    return response.data;
  }

  /**
   * Effectue une requête PATCH avec filtrage contextuel automatique
   */
  async patch<T = any>(url: string, data: any = {}, params: Record<string, any> = {}): Promise<T> {
    const contextParams = getApiFilterParams();
    const mergedParams = { ...params, ...contextParams };
    const contextHeaders = getContextHeaders();
    
    const queryString = new URLSearchParams(mergedParams).toString();
    const fullUrl = queryString ? `${url}?${queryString}` : url;
    
    const response = await api.patch(fullUrl, data, {
      headers: contextHeaders
    });
    
    return response.data;
  }

  /**
   * Effectue une requête DELETE avec filtrage contextuel automatique
   */
  async delete<T = any>(url: string, params: Record<string, any> = {}): Promise<T> {
    const contextParams = getApiFilterParams();
    const mergedParams = { ...params, ...contextParams };
    const contextHeaders = getContextHeaders();
    
    const queryString = new URLSearchParams(mergedParams).toString();
    const fullUrl = queryString ? `${url}?${queryString}` : url;
    
    const response = await api.delete(fullUrl, {
      headers: contextHeaders
    });
    
    return response.data;
  }

  /**
   * Récupère les données avec filtrage contextuel et pagination
   */
  async getPaginated<T = any>(
    url: string, 
    page: number = 1, 
    pageSize: number = 20,
    additionalParams: Record<string, any> = {}
  ): Promise<{
    results: T[];
    count: number;
    next: string | null;
    previous: string | null;
    page: number;
    pageSize: number;
  }> {
    const params = {
      page,
      page_size: pageSize,
      ...additionalParams
    };
    
    return this.get(url, params);
  }

  /**
   * Récupère les statistiques avec filtrage contextuel
   */
  async getStatistics(endpoint: string, params: Record<string, any> = {}): Promise<any> {
    return this.get(`/statistics/${endpoint}`, params);
  }

  /**
   * Récupère les données de pesée avec filtrage contextuel
   */
  async getWeighings(params: Record<string, any> = {}): Promise<any> {
    return this.get('/weighing/weighings/', params);
  }

  /**
   * Récupère les données de stock avec filtrage contextuel
   */
  async getStock(params: Record<string, any> = {}): Promise<any> {
    return this.get('/stock/items/', params);
  }

  /**
   * Récupère les utilisateurs avec filtrage contextuel
   */
  async getUsers(params: Record<string, any> = {}): Promise<any> {
    return this.get('/administration/users/', params);
  }

  /**
   * Récupère les sites avec filtrage contextuel
   */
  async getSites(params: Record<string, any> = {}): Promise<any> {
    return this.get('/sitesmgmt/sites/', params);
  }

  /**
   * Récupère les tenants avec filtrage contextuel
   */
  async getTenants(params: Record<string, any> = {}): Promise<any> {
    return this.get('/platformmgmt/tenants/', params);
  }
}

// Instance singleton
const contextualApiService = new ContextualApiService();
export default contextualApiService;
