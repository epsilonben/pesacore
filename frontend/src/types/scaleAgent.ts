// Types et interfaces pour la communication avec le Scale Agent local

export interface ScaleAgentConfig {
  /** URL WebSocket du Scale Agent local */
  wsUrl: string;
  /** Port du Scale Agent */
  port: number;
  /** Nom du pont bascule */
  pontBasculeName: string;
  /** ID du site */
  siteId: string;
  /** ID du pont bascule */
  pontBasculeId: string;
  /** Configuration de reconnexion */
  reconnect: {
    enabled: boolean;
    maxAttempts: number;
    delay: number;
  };
  /** Configuration de la balance */
  scale: {
    unit: string;
    precision: number;
    stabilityThreshold: number;
  };
}

export interface WeightData {
  /** Poids mesuré (alias pour gross_weight) */
  weight?: number;
  /** Poids brut (propriété principale du Scale Agent) */
  gross_weight: number;
  /** Unité de mesure */
  unit: string;
  /** Indique si le poids est stable */
  stable?: boolean;
  /** Timestamp de la mesure */
  timestamp?: string;
  /** Nom de l'appareil */
  device?: string;
  /** Statut de la mesure */
  status: 'OK' | 'error' | 'unstable';
  /** Message d'erreur si applicable */
  error?: string;
  /** Format brut du poids */
  raw?: string;
  /** Code du site */
  site_code?: string;
  /** ID de l'appareil */
  device_id?: string;
  /** Code du tenant */
  tenant_code?: string;
  /** Timestamp de mesure */
  measure_ts?: string;
}

// Alias avec suffixe Type pour éviter la confusion
export type WeightDataType = WeightData;
export type ScaleCommandType = ScaleCommand;
export type ScaleAgentConfigType = ScaleAgentConfig;
export type ScaleAgentStatusType = ScaleAgentStatus;
export type PontBasculeType = PontBascule;

export interface ScaleCommand {
  /** Type de commande */
  action: 'refresh' | 'tare' | 'calibrate' | 'ping' | 'get_info';
  /** Données supplémentaires */
  data?: any;
  /** ID de la commande pour le suivi */
  commandId?: string;
}

export interface ScaleAgentStatus {
  /** Statut de la connexion */
  connected: boolean;
  /** Dernière mesure reçue */
  lastWeight?: WeightData;
  /** Dernière erreur */
  lastError?: string;
  /** Nombre de tentatives de reconnexion */
  reconnectAttempts: number;
  /** Timestamp de la dernière connexion */
  lastConnectedAt?: string;
  /** Latence de la connexion */
  latency?: number;
}

export interface ScaleAgentResponse {
  /** Type de réponse */
  type: 'weight_data' | 'command_response' | 'error' | 'info';
  /** Données de la réponse */
  data: any;
  /** Timestamp de la réponse */
  timestamp: string;
  /** ID de la commande si applicable */
  commandId?: string;
}

export interface ScaleAgentSettings {
  /** Configuration par défaut */
  defaultConfig: ScaleAgentConfig;
  /** Configurations par site */
  siteConfigs: Record<string, ScaleAgentConfig[]>;
  /** Configuration active */
  activeConfig: ScaleAgentConfig | null;
}

export interface PontBascule {
  id: string; // UUID du backend
  code: string; // Code unique du pont bascule
  name: string;
  tenantId: string; // ID du tenant
  siteId: string;
  location?: string;
  description?: string;
  is_default: boolean; // Indique si c'est le pont par defaut pour le site
  status: 'active' | 'inactive' | 'maintenance';
  
  // Informations du tenant (depuis le backend)
  tenant_id?: string;
  tenant_name?: string;
  tenant_code?: string;
  
  // Informations du site (depuis le backend)
  site_id?: string;
  site_name?: string;
  site_code?: string;
  
  // Configuration Scale Agent
  wsUrl?: string;
  port?: number; // Port HTTP
  port_ws?: number; // Port WebSocket
  scaleUnit?: string;
  scalePrecision?: number;
  stabilityThreshold?: number;
  
  // Configuration de reconnexion
  reconnectEnabled?: boolean;
  reconnectMaxAttempts?: number;
  reconnectDelay?: number;
  
  // Configuration réseau
  networkIpAddress?: string;
  networkSubnet?: string;
  networkGateway?: string;
  networkDns?: string;
  
  // Informations de l'agent local
  agentLocalIp?: string;
  agentMacAddress?: string;
  agentHostname?: string;
  agentOsInfo?: string;
  
  // Statuts de l'agent
  agentInstallationStatus?: string;
  agentNetworkStatus?: string;
  agentServiceStatus?: string;
  
  // Configuration du service de l'agent
  agentServiceName?: string;
  agentServiceDisplayName?: string;
  agentServiceStartupType?: string;
  
  // Informations de sécurité de l'agent
  agentApiKey?: string;
  agentKeyGeneratedAt?: string;
  agentKeyLength?: number;
  
  // Informations de la balance de l'agent
  agentBalanceConnected?: boolean;
  agentBalanceModel?: string;
  agentBalanceSerialNumber?: string;
  agentBalanceCalibrationDate?: string;
  agentBalanceNextCalibration?: string;
  agentBalancePort?: string;
  agentBalanceBaudRate?: string;
  
  // Informations de communication de l'agent
  agentLastCommunication?: string;
  agentApiEndpoint?: string;
  agentWebsocketEndpoint?: string;
  
  // Endpoints de l'agent
  agentHealthEndpoint?: string;
  agentWeighReadEndpoint?: string;
  agentWeighStreamEndpoint?: string;
  
  // Version de l'agent
  agentVersion?: string;
  
  // Informations de monitoring de l'agent
  agentLogLevel?: string;
  agentHeartbeatInterval?: number;
  agentMaxRetries?: number;
  agentSyncInterval?: number;
  
  // Configuration de sécurité
  apiKey?: string;
  apiSecretKey?: string; // Clé secrète pour authentifier les données de l'agent local
  allowedOrigins?: string[];
  requireAuthentication?: boolean;
  
  // Calibration
  lastCalibration?: string;
  nextCalibration?: string;
  
  // Audit
  createdAt?: string;
  updatedAt?: string;
  createdBy?: string;
  updatedBy?: string;
  
  // Champs additionnels détectés par l'agent
  agentInstallDate?: string;
  agentInstallerVersion?: string;
  agentDetectedLocalIp?: string;
  agentDetectedGateway?: string;
  agentDetectedDns?: string;
  agentDetectedSubnetMask?: string;
  agentConfiguredLocalIp?: string;
  agentConfiguredGateway?: string;
  agentConfiguredDns?: string;
  agentConfiguredSubnetMask?: string;
  
  // Propriétés calculées (depuis le backend)
  scaleAgentConfig?: ScaleAgentConfig;
  networkConfig?: {
    ipAddress: string;
    subnet: string;
    gateway: string;
    dns: string;
    localIp?: string;
    macAddress?: string;
    hostname?: string;
    osInfo?: string;
  };
  securityConfig?: {
    apiKey: string;
    allowedOrigins: string[];
    requireAuthentication: boolean;
  };
}
