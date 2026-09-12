/**
 * Configuration pour la connexion au Scale Agent
 * Gère les différentes stratégies selon l'environnement (dev/prod)
 */

export interface ScaleAgentConfig {
  // Stratégies de connexion disponibles
  strategies: {
    proxyServer: boolean;      // Via proxy du serveur
    localhost: boolean;        // Direct localhost (dev uniquement)
    websocket: boolean;        // WebSocket directe
    extension: boolean;        // Extension navigateur
    desktop: boolean;          // Application desktop
  };
  
  // URLs de fallback
  fallbackUrls: {
    proxyServer: string;       // Endpoint proxy du serveur
    localhost: string;         // Localhost pour développement
  };
  
  // Timeouts
  timeouts: {
    healthCheck: number;       // Timeout pour vérification santé
    websocket: number;         // Timeout pour WebSocket
    proxy: number;             // Timeout pour proxy
  };
  
  // Messages d'erreur
  errorMessages: {
    cors: string;              // Erreur CORS
    noConnection: string;      // Aucune connexion
    proxyUnavailable: string;  // Proxy indisponible
  };
}

// Configuration pour le développement
export const devConfig: ScaleAgentConfig = {
  strategies: {
    proxyServer: false,        // Pas de proxy en dev
    localhost: true,           // Localhost autorisé
    websocket: true,           // WebSocket autorisé
    extension: false,          // Pas d'extension en dev
    desktop: false,            // Pas d'app desktop en dev
  },
  
  fallbackUrls: {
    proxyServer: '/api/scale-agent-proxy',
    localhost: 'http://localhost:9090',
  },
  
  timeouts: {
    healthCheck: 5000,         // 5 secondes
    websocket: 5000,           // 5 secondes
    proxy: 10000,              // 10 secondes
  },
  
  errorMessages: {
    cors: 'Erreur CORS détectée. En développement, utilisez localhost.',
    noConnection: 'Aucune connexion au Scale Agent disponible.',
    proxyUnavailable: 'Proxy serveur non disponible en développement.',
  },
};

// Configuration pour la production
export const prodConfig: ScaleAgentConfig = {
  strategies: {
    proxyServer: true,         // Proxy serveur recommandé
    localhost: false,          // Localhost interdit en prod
    websocket: true,           // WebSocket autorisé
    extension: true,           // Extension recommandée
    desktop: true,             // App desktop recommandée
  },
  
  fallbackUrls: {
    proxyServer: '/api/scale-agent-proxy',
    localhost: '',             // Pas de localhost en prod
  },
  
  timeouts: {
    healthCheck: 10000,        // 10 secondes (réseau plus lent)
    websocket: 10000,          // 10 secondes
    proxy: 15000,              // 15 secondes
  },
  
  errorMessages: {
    cors: 'Erreur CORS en production. Utilisez le proxy serveur ou l\'extension.',
    noConnection: 'Scale Agent non accessible. Vérifiez la configuration réseau.',
    proxyUnavailable: 'Proxy serveur indisponible. Contactez l\'administrateur.',
  },
};

// Configuration active selon l'environnement
export const getActiveConfig = (): ScaleAgentConfig => {
  const isDevelopment = (import.meta.env as { MODE?: string }).MODE === 'development' || 
                       window.location.hostname === 'localhost' || 
                       window.location.hostname === '127.0.0.1';
  
  return isDevelopment ? devConfig : prodConfig;
};

// Fonctions utilitaires
export const isLocalhostAllowed = (): boolean => {
  return getActiveConfig().strategies.localhost;
};

export const isProxyServerAvailable = (): boolean => {
  return getActiveConfig().strategies.proxyServer;
};

export const getHealthCheckTimeout = (): number => {
  return getActiveConfig().timeouts.healthCheck;
};

export const getWebSocketTimeout = (): number => {
  return getActiveConfig().timeouts.websocket;
};

export const getProxyTimeout = (): number => {
  return getActiveConfig().timeouts.proxy;
};

// Messages d'aide pour l'utilisateur
export const getHelpMessage = (): string => {
  const config = getActiveConfig();
  
  if (config.strategies.proxyServer) {
    return '✅ Proxy serveur disponible - Connexion sécurisée recommandée';
  }
  
  if (config.strategies.extension) {
    return '📱 Extension navigateur recommandée pour contourner CORS';
  }
  
  if (config.strategies.desktop) {
    return '💻 Application desktop recommandée pour une meilleure intégration';
  }
  
  return '⚠️ Aucune solution CORS disponible. Contactez l\'administrateur.';
};

// Configuration des endpoints proxy
export const getProxyEndpoints = (pontId: string) => ({
  health: `/api/scale-agent-proxy/${pontId}/health`,
  weighRead: `/api/scale-agent-proxy/${pontId}/weigh/read`,
  weighStream: `/api/scale-agent-proxy/${pontId}/weigh/stream`,
});

export default getActiveConfig;
