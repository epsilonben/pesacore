/**
 * Configuration des URLs pour différents environnements
 */

export const getWebSocketUrl = (): string => {
  // En production, utiliser l'URL de production
  if ((import.meta.env as { MODE?: string }).MODE === 'production') {
    return 'wss://api.pesacore.app/ws';
  }
  
  // En développement, utiliser l'URL de développement
  return (import.meta.env as any).VITE_WS_URL || 'ws://127.0.0.1:8000';
};

export const getApiBaseUrl = (): string => {
  // En production, utiliser l'URL de production
  if ((import.meta.env as { MODE?: string }).MODE === 'production') {
    return 'https://api.pesacore.app/api/v1';
  }
  
  // En développement : 127.0.0.1 par défaut (voir api.ts) pour éviter les timeouts si
  // localhost → IPv6. Surcharge possible avec VITE_API_BASE_URL.
  return (import.meta.env as any).VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1';
};