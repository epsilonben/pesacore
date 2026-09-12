// import { WeightData } from '@/components/WeightCapture';

export interface WeightData {
  weight: number;
  unit: string;
  timestamp: number;
  stable: boolean;
}

export interface ScaleAgentConfig {
  wsUrl: string;
  reconnectInterval: number;
  maxReconnectAttempts: number;
}

export interface ScaleAgentStatus {
  isConnected: boolean;
  lastError?: string;
  reconnectAttempts: number;
  deviceInfo?: {
    name: string;
    version: string;
    calibrationDate?: string;
  };
}

class ScaleAgentService {
  private ws: WebSocket | null = null;
  private reconnectTimeout: NodeJS.Timeout | null = null;
  private reconnectAttempts = 0;
  private config: ScaleAgentConfig;
  private status: ScaleAgentStatus;
  private listeners: Map<string, Function[]> = new Map();

  constructor(config: Partial<ScaleAgentConfig> = {}) {
    this.config = {
      wsUrl: 'ws://127.0.0.1:9091/weigh/stream',
      reconnectInterval: 5000,
      maxReconnectAttempts: 10,
      ...config
    };

    this.status = {
      isConnected: false,
      reconnectAttempts: 0
    };
  }

  // Connexion au Scale Agent
  connect(): Promise<boolean> {
    return new Promise((resolve) => {
      try {
        this.ws = new WebSocket(this.config.wsUrl);
        
        this.ws.onopen = () => {
          this.status.isConnected = true;
          this.status.reconnectAttempts = 0;
          this.status.lastError = undefined;
          this.emit('connected');
          resolve(true);
        };

        this.ws.onmessage = (event) => {
          try {
            const data: WeightData = JSON.parse(event.data);
            this.emit('weightUpdate', data);
          } catch (error) {
            console.error('Scale Agent: Erreur parsing message:', error);
          }
        };

        this.ws.onclose = (event) => {
          this.status.isConnected = false;
          this.emit('disconnected', event);
          resolve(false);
          
          // Tentative de reconnexion automatique
          if (this.reconnectAttempts < this.config.maxReconnectAttempts) {
            this.scheduleReconnect();
          }
        };

        this.ws.onerror = (error: Event) => {
          this.status.lastError = String(error);
          this.emit('error', error);
          console.error('Scale Agent: Erreur WebSocket:', error);
          resolve(false);
        };

      } catch (error) {
        this.status.lastError = String(error);
        console.error('Scale Agent: Erreur connexion:', error);
        resolve(false);
      }
    });
  }

  // Déconnexion
  disconnect(): void {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
    
    if (this.reconnectTimeout) {
      clearTimeout(this.reconnectTimeout);
      this.reconnectTimeout = null;
    }
    
    this.status.isConnected = false;
    this.emit('disconnected');
  }

  // Envoyer une commande au Scale Agent
  sendCommand(command: any): boolean {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      try {
        this.ws.send(JSON.stringify(command));
        return true;
      } catch (error) {
        console.error('Scale Agent: Erreur envoi commande:', error);
        return false;
      }
    }
    return false;
  }

  // Commande de rafraîchissement
  refresh(): boolean {
    return this.sendCommand({ action: 'refresh' });
  }

  // Commande de tarage
  tare(): boolean {
    return this.sendCommand({ action: 'tare' });
  }

  // Commande de calibrage
  calibrate(): boolean {
    return this.sendCommand({ action: 'calibrate' });
  }

  // Obtenir le statut de connexion
  getStatus(): ScaleAgentStatus {
    return { ...this.status };
  }

  // Écouter les événements
  on(event: string, callback: Function): void {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, []);
    }
    this.listeners.get(event)!.push(callback);
  }

  // Supprimer un écouteur
  off(event: string, callback: Function): void {
    if (this.listeners.has(event)) {
      const callbacks = this.listeners.get(event)!;
      const index = callbacks.indexOf(callback);
      if (index > -1) {
        callbacks.splice(index, 1);
      }
    }
  }

  // Émettre un événement
  private emit(event: string, data?: any): void {
    if (this.listeners.has(event)) {
      this.listeners.get(event)!.forEach(callback => {
        try {
          callback(data);
        } catch (error) {
          console.error(`Scale Agent: Erreur dans le callback ${event}:`, error);
        }
      });
    }
  }

  // Programmer une reconnexion
  private scheduleReconnect(): void {
    if (this.reconnectTimeout) {
      clearTimeout(this.reconnectTimeout);
    }

    this.reconnectAttempts++;
    this.reconnectTimeout = setTimeout(() => {
      if (!this.status.isConnected) {
        this.connect();
      }
    }, this.config.reconnectInterval);
  }

  // Vérifier la santé de la connexion
  ping(): boolean {
    return this.sendCommand({ action: 'ping', timestamp: Date.now() });
  }

  // Obtenir les informations de l'appareil
  getDeviceInfo(): Promise<any> {
    return new Promise((resolve, reject) => {
      if (!this.status.isConnected) {
        reject(new Error('Non connecté'));
        return;
      }

      const timeout = setTimeout(() => {
        reject(new Error('Timeout'));
      }, 5000);

      const handleMessage = (data: any) => {
        if (data.action === 'deviceInfo') {
          clearTimeout(timeout);
          this.off('weightUpdate', handleMessage);
          resolve(data);
        }
      };

      this.on('weightUpdate', handleMessage);
      this.sendCommand({ action: 'getDeviceInfo' });
    });
  }

  // Configuration avancée
  updateConfig(newConfig: Partial<ScaleAgentConfig>): void {
    this.config = { ...this.config, ...newConfig };
  }

  // Nettoyage
  destroy(): void {
    this.disconnect();
    this.listeners.clear();
  }
}

// Instance singleton
const scaleAgentService = new ScaleAgentService();

export default scaleAgentService;
export { ScaleAgentService };
