import { getActiveConfig, getProxyEndpoints } from '../config/scaleAgentConfig';

export interface ConnectionResult {
  success: boolean;
  method: 'proxy' | 'localhost' | 'websocket' | 'direct';
  data?: any;
  error?: string;
  latency?: number;
}

export interface ScaleAgentEndpoints {
  health: string;
  weighRead: string;
  weighStream: string;
}

/**
 * Service de gestion des connexions au Scale Agent
 * Gère les différentes stratégies selon l'environnement
 */
export class ScaleAgentConnectionService {
  private static instance: ScaleAgentConnectionService;
  
  private constructor() {}
  
  static getInstance(): ScaleAgentConnectionService {
    if (!ScaleAgentConnectionService.instance) {
      ScaleAgentConnectionService.instance = new ScaleAgentConnectionService();
    }
    return ScaleAgentConnectionService.instance;
  }

  /**
   * Teste la connectivité via proxy serveur
   */
  async testViaProxy(pontId: string, apiKey?: string): Promise<ConnectionResult> {
    const config = getActiveConfig();
    const startTime = Date.now();
    
    if (!config.strategies.proxyServer) {
      return {
        success: false,
        method: 'proxy',
        error: config.errorMessages.proxyUnavailable
      };
    }

    try {
      const proxyEndpoints = getProxyEndpoints(pontId);
      const response = await fetch(proxyEndpoints.health, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token') || ''}`,
          ...(apiKey && { 'x-api-key': apiKey })
        },
        signal: AbortSignal.timeout(config.timeouts.proxy)
      });

      if (response.ok) {
        const data = await response.json();
        return {
          success: true,
          method: 'proxy',
          data,
          latency: Date.now() - startTime
        };
      } else {
        return {
          success: false,
          method: 'proxy',
          error: `Erreur HTTP ${response.status}: ${response.statusText}`
        };
      }
    } catch (error: any) {
      return {
        success: false,
        method: 'proxy',
        error: error.message || 'Erreur de connexion au proxy'
      };
    }
  }

  /**
   * Teste la connectivité via localhost (développement uniquement)
   */
  async testViaLocalhost(endpoint: string, apiKey?: string): Promise<ConnectionResult> {
    const config = getActiveConfig();
    const startTime = Date.now();
    
    if (!config.strategies.localhost) {
      return {
        success: false,
        method: 'localhost',
        error: 'Localhost non autorisé en production'
      };
    }

    try {
      // Convertir l'endpoint en localhost
      const localhostEndpoint = this.convertToLocalhost(endpoint);
      
      const response = await fetch(localhostEndpoint, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          ...(apiKey && { 'x-api-key': apiKey })
        },
        signal: AbortSignal.timeout(config.timeouts.healthCheck)
      });

      if (response.ok) {
        const data = await response.json();
        return {
          success: true,
          method: 'localhost',
          data,
          latency: Date.now() - startTime
        };
      } else {
        return {
          success: false,
          method: 'localhost',
          error: `Erreur HTTP ${response.status}: ${response.statusText}`
        };
      }
    } catch (error: any) {
      return {
        success: false,
        method: 'localhost',
        error: error.message || 'Erreur de connexion localhost'
      };
    }
  }

  /**
   * Teste la connectivité via WebSocket directe
   */
  async testViaWebSocket(wsUrl: string, _pontId: string): Promise<ConnectionResult> {
    const config = getActiveConfig();
    const startTime = Date.now();
    
    if (!config.strategies.websocket) {
      return {
        success: false,
        method: 'websocket',
        error: 'WebSocket non autorisé'
      };
    }

    return new Promise((resolve) => {
      try {
        const ws = new WebSocket(wsUrl);
        const timeout = setTimeout(() => {
          ws.close();
          resolve({
            success: false,
            method: 'websocket',
            error: `Timeout WebSocket (${config.timeouts.websocket}ms)`
          });
        }, config.timeouts.websocket);

        ws.onopen = () => {
          clearTimeout(timeout);
          ws.close();
          resolve({
            success: true,
            method: 'websocket',
            latency: Date.now() - startTime
          });
        };

        ws.onerror = () => {
          clearTimeout(timeout);
          resolve({
            success: false,
            method: 'websocket',
            error: 'Erreur WebSocket'
          });
        };

        ws.onclose = () => {
          clearTimeout(timeout);
        };
      } catch (error: any) {
        resolve({
          success: false,
          method: 'websocket',
          error: error.message || 'Erreur de création WebSocket'
        });
      }
    });
  }

  /**
   * Teste la connectivité via IP directe (peut avoir des problèmes CORS)
   */
  async testViaDirectIP(endpoint: string, apiKey?: string): Promise<ConnectionResult> {
    const config = getActiveConfig();
    const startTime = Date.now();
    
    try {
      const response = await fetch(endpoint, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          ...(apiKey && { 'x-api-key': apiKey })
        },
        signal: AbortSignal.timeout(config.timeouts.healthCheck)
      });

      if (response.ok) {
        const data = await response.json();
        return {
          success: true,
          method: 'direct',
          data,
          latency: Date.now() - startTime
        };
      } else {
        return {
          success: false,
          method: 'direct',
          error: `Erreur HTTP ${response.status}: ${response.statusText}`
        };
      }
    } catch (error: any) {
      // En production, les erreurs CORS sont probables
      if (error.name === 'TypeError' && error.message.includes('CORS')) {
        return {
          success: false,
          method: 'direct',
          error: config.errorMessages.cors
        };
      }
      
      return {
        success: false,
        method: 'direct',
        error: error.message || 'Erreur de connexion directe'
      };
    }
  }

  /**
   * Teste toutes les stratégies disponibles et retourne la meilleure
   */
  async testAllStrategies(
    pontId: string, 
    healthEndpoint: string, 
    wsUrl: string, 
    apiKey?: string
  ): Promise<ConnectionResult> {
    const config = getActiveConfig();
    const results: ConnectionResult[] = [];

    // Stratégie 1: Proxy serveur (priorité haute)
    if (config.strategies.proxyServer) {
      const proxyResult = await this.testViaProxy(pontId, apiKey);
      results.push(proxyResult);
      
      if (proxyResult.success) {
        return proxyResult;
      }
    }

    // Stratégie 2: Localhost (développement uniquement)
    if (config.strategies.localhost) {
      const localhostResult = await this.testViaLocalhost(healthEndpoint, apiKey);
      results.push(localhostResult);
      
      if (localhostResult.success) {
        return localhostResult;
      }
    }

    // Stratégie 3: WebSocket directe
    if (config.strategies.websocket && wsUrl) {
      const wsResult = await this.testViaWebSocket(wsUrl, pontId);
      results.push(wsResult);
      
      if (wsResult.success) {
        return wsResult;
      }
    }

    // Stratégie 4: IP directe (dernier recours)
    const directResult = await this.testViaDirectIP(healthEndpoint, apiKey);
    results.push(directResult);

    // Retourner le meilleur résultat ou l'erreur la plus informative
    const successfulResults = results.filter(r => r.success);
    if (successfulResults.length > 0) {
      // Retourner le plus rapide
      return successfulResults.reduce((best, current) => 
        (current.latency || 0) < (best.latency || 0) ? current : best
      );
    }

    // Aucune stratégie n'a fonctionné, retourner l'erreur la plus informative
    // const proxyError = results.find(r => r.method === 'proxy');
    const corsError = results.find(r => r.error?.includes('CORS'));
    
    if (corsError) {
      return {
        success: false,
        method: 'direct',
        error: `${config.errorMessages.cors}\n\nSolutions recommandées:\n` +
               `${config.strategies.proxyServer ? '• Utiliser le proxy serveur\n' : ''}` +
               `${config.strategies.extension ? '• Installer l\'extension navigateur\n' : ''}` +
               `${config.strategies.desktop ? '• Utiliser l\'application desktop\n' : ''}`
      };
    }

    return {
      success: false,
      method: 'direct',
      error: config.errorMessages.noConnection
    };
  }

  /**
   * Convertit une URL en localhost en conservant le port
   */
  private convertToLocalhost(url: string): string {
    const urlParts = url.match(/^https?:\/\/([^\/:]+)(?::(\d+))?(\/.*)?$/);
    if (urlParts) {
      return `${url.startsWith('https') ? 'https' : 'http'}://localhost${urlParts[2] ? ':' + urlParts[2] : ''}${urlParts[3] || ''}`;
    }
    return url.replace(/^https?:\/\/[^\/]+/, url.startsWith('https') ? 'https://localhost' : 'http://localhost');
  }

  /**
   * Obtient les endpoints proxy pour un pont donné
   */
  getProxyEndpoints(pontId: string): ScaleAgentEndpoints {
    return getProxyEndpoints(pontId);
  }

  /**
   * Vérifie si une stratégie est disponible
   */
  isStrategyAvailable(strategy: keyof ReturnType<typeof getActiveConfig>['strategies']): boolean {
    const config = getActiveConfig();
    return config.strategies[strategy];
  }
}

export default ScaleAgentConnectionService;
