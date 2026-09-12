/**
 * Configuration du Scale Agent (service local de balance)
 */

export interface ScaleAgentConfig {
  // URL WebSocket du Scale Agent
  wsUrl: string;
  
  // Intervalle de reconnexion en millisecondes
  reconnectInterval: number;
  
  // Nombre maximum de tentatives de reconnexion
  maxReconnectAttempts: number;
  
  // Timeout pour les commandes en millisecondes
  commandTimeout: number;
  
  // Configuration de la balance
  scale: {
    // Unité de poids par défaut
    defaultUnit: string;
    
    // Précision de la balance (nombre de décimales)
    precision: number;
    
    // Seuil de stabilité du poids (en grammes)
    stabilityThreshold: number;
    
    // Délai de stabilisation (en millisecondes)
    stabilityDelay: number;
  };
  
  // Configuration des notifications
  notifications: {
    // Activer les notifications sonores
    soundEnabled: boolean;
    
    // Activer les notifications visuelles
    visualEnabled: boolean;
    
    // Seuil de poids pour les alertes (en kg)
    weightAlertThreshold: number;
  };
}

// Configuration par défaut
export const defaultScaleAgentConfig: ScaleAgentConfig = {
      wsUrl: (import.meta.env as any).VITE_SCALE_AGENT_WS_URL || 'ws://127.0.0.1:9091/weigh/stream',
  reconnectInterval: parseInt((import.meta.env as any).VITE_SCALE_AGENT_RECONNECT_INTERVAL || '5000'),
  maxReconnectAttempts: parseInt((import.meta.env as any).VITE_SCALE_AGENT_MAX_RECONNECT_ATTEMPTS || '10'),
  commandTimeout: parseInt((import.meta.env as any).VITE_SCALE_AGENT_COMMAND_TIMEOUT || '5000'),
  
  scale: {
    defaultUnit: 'kg',
    precision: 2,
    stabilityThreshold: 10, // 10 grammes
    stabilityDelay: 1000, // 1 seconde
  },
  
  notifications: {
    soundEnabled: true,
    visualEnabled: true,
    weightAlertThreshold: 50000, // 50 tonnes
  },
};

// Configuration pour l'environnement de développement
export const devScaleAgentConfig: ScaleAgentConfig = {
  ...defaultScaleAgentConfig,
      wsUrl: 'ws://127.0.0.1:9091/weigh/stream',
  notifications: {
    ...defaultScaleAgentConfig.notifications,
    soundEnabled: false, // Désactiver le son en développement
  },
};

// Configuration pour l'environnement de production
export const prodScaleAgentConfig: ScaleAgentConfig = {
  ...defaultScaleAgentConfig,
  wsUrl: (import.meta.env as any).VITE_SCALE_AGENT_WS_URL || 'wss://api.pontbascule.ci/scale/weight',
  reconnectInterval: 3000, // Reconnexion plus rapide en production
  maxReconnectAttempts: 20, // Plus de tentatives en production
};

// Fonction pour obtenir la configuration selon l'environnement
export function getScaleAgentConfig(): ScaleAgentConfig {
  const mode = (import.meta.env as { MODE?: string }).MODE;
  if (mode === 'development') {
    return devScaleAgentConfig;
  } else if (mode === 'production') {
    return prodScaleAgentConfig;
  }
  
  return defaultScaleAgentConfig;
}

// Validation de la configuration
export function validateScaleAgentConfig(config: ScaleAgentConfig): string[] {
  const errors: string[] = [];
  
  if (!config.wsUrl) {
    errors.push('URL WebSocket manquante');
  }
  
  if (config.reconnectInterval < 1000) {
    errors.push('Intervalle de reconnexion trop court (minimum 1000ms)');
  }
  
  if (config.maxReconnectAttempts < 1) {
    errors.push('Nombre de tentatives de reconnexion invalide');
  }
  
  if (config.commandTimeout < 1000) {
    errors.push('Timeout des commandes trop court (minimum 1000ms)');
  }
  
  if (config.scale.precision < 0 || config.scale.precision > 5) {
    errors.push('Précision de la balance invalide (0-5 décimales)');
  }
  
  if (config.scale.stabilityThreshold < 0) {
    errors.push('Seuil de stabilité invalide');
  }
  
  if (config.scale.stabilityDelay < 100) {
    errors.push('Délai de stabilisation trop court (minimum 100ms)');
  }
  
  return errors;
}

// Configuration pour les tests
export const testScaleAgentConfig: ScaleAgentConfig = {
  ...defaultScaleAgentConfig,
  wsUrl: 'ws://127.0.0.1:9091/weigh/stream',
  reconnectInterval: 100, // Reconnexion rapide pour les tests
  maxReconnectAttempts: 3, // Peu de tentatives pour les tests
  commandTimeout: 1000, // Timeout court pour les tests
};

export default getScaleAgentConfig;
