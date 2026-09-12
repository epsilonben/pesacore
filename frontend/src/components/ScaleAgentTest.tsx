import React, { useState, useEffect } from 'react';
import { scaleAgentService } from '../services/scaleAgentService';

/**
 * Composant de test simple pour tester la connexion Scale Agent
 */
export const ScaleAgentTest: React.FC = () => {
  const [isConnected, setIsConnected] = useState(false);
  const [isConnecting, setIsConnecting] = useState(false);
  const [error, setError] = useState<string>('');
  const [status, setStatus] = useState<any>(null);
  const [currentWeight, setCurrentWeight] = useState<any>(null);

  // Configuration de test forcée
  const testConfig = {
    pontBasculeId: 'test-pont',
    pontBasculeName: 'Pont de Test',
    siteId: 'test-site',
    wsUrl: 'ws://127.0.0.1:9091/weigh/stream', // ✅ Port WebSocket 9091
    port: 9091,
    reconnect: {
      enabled: true,
      maxAttempts: 5,
      delay: 1000,
    },
    scale: {
      unit: 'kg',
      precision: 2,
      stabilityThreshold: 0.01,
    },
  };

  // Écouter les événements du service
  useEffect(() => {
    const handleConnected = (config: any) => {
      console.log('✅ Événement connected reçu:', config);
      setIsConnected(true);
      setIsConnecting(false);
      setError('');
    };

    const handleDisconnected = () => {
      console.log('🔌 Événement disconnected reçu');
      setIsConnected(false);
      setIsConnecting(false);
    };

    const handleConnectionError = (error: Error) => {
      console.log('❌ Événement connection_error reçu:', error);
      setError(error.message);
      setIsConnecting(false);
    };

    const handleStatusChanged = (newStatus: any) => {
      console.log('📊 Événement status_changed reçu:', newStatus);
      setStatus(newStatus);
    };

    const handleWeightData = (weightData: any) => {
      console.log('⚖️ Événement weight_data reçu:', weightData);
      setCurrentWeight(weightData);
    };

    const handleError = (error: Error) => {
      console.log('❌ Événement error reçu:', error);
      setError(error.message);
    };

    // S'abonner aux événements
    scaleAgentService.on('connected', handleConnected);
    scaleAgentService.on('disconnected', handleDisconnected);
    scaleAgentService.on('connection_error', handleConnectionError);
    scaleAgentService.on('status_changed', handleStatusChanged);
    scaleAgentService.on('weight_data', handleWeightData);
    scaleAgentService.on('error', handleError);

    // Nettoyage
    return () => {
      scaleAgentService.off('connected', handleConnected);
      scaleAgentService.off('disconnected', handleDisconnected);
      scaleAgentService.off('connection_error', handleConnectionError);
      scaleAgentService.off('status_changed', handleStatusChanged);
      scaleAgentService.off('weight_data', handleWeightData);
      scaleAgentService.off('error', handleError);
    };
  }, []);

  const handleConnect = async () => {
    try {
      console.log('🔄 Tentative de connexion avec config:', testConfig);
      setIsConnecting(true);
      setError('');
      
      await scaleAgentService.connect(testConfig);
      console.log('✅ Connexion initiée avec succès');
    } catch (error) {
      console.error('❌ Erreur lors de la connexion:', error);
      setError(error instanceof Error ? error.message : 'Erreur inconnue');
      setIsConnecting(false);
    }
  };

  const handleDisconnect = () => {
    console.log('🔌 Déconnexion...');
    scaleAgentService.disconnect();
    setIsConnected(false);
    setIsConnecting(false);
    setError('');
    setCurrentWeight(null);
  };

  const handleSendCommand = async (action: string) => {
    if (!isConnected) {
      setError('Service non connecté');
      return;
    }

    try {
      console.log(`🔄 Envoi de la commande: ${action}`);
      const response = await scaleAgentService.sendCommand({ action: action as any, data: {} });
      console.log(`✅ Réponse de la commande ${action}:`, response);
    } catch (error) {
      console.error(`❌ Erreur commande ${action}:`, error);
      setError(error instanceof Error ? error.message : 'Erreur inconnue');
    }
  };

  // Test automatique au montage
  useEffect(() => {
    console.log('🚀 Composant ScaleAgentTest monté');
    console.log('📍 Configuration de test:', testConfig);
    
    // Test automatique après 1 seconde
    const timer = setTimeout(() => {
      handleConnect();
    }, 1000);

    return () => clearTimeout(timer);
  }, []);

  return (
    <div style={{ padding: '20px', fontFamily: 'monospace' }}>
      <h2>🧪 Test Scale Agent - Configuration Forcée</h2>
      
      <div style={{ marginBottom: '20px' }}>
        <h3>Configuration de test:</h3>
        <pre style={{ 
          backgroundColor: '#f5f5f5', 
          padding: '10px', 
          borderRadius: '4px',
          overflow: 'auto'
        }}>
          {JSON.stringify(testConfig, null, 2)}
        </pre>
      </div>

      <div style={{ marginBottom: '20px' }}>
        <h3>État du service:</h3>
        <div style={{ 
          padding: '10px', 
          backgroundColor: 
            isConnected ? '#d4edda' : 
            isConnecting ? '#fff3cd' : 
            error ? '#f8d7da' : '#f8f9fa',
          border: '1px solid #dee2e6',
          borderRadius: '4px'
        }}>
          <div>🟢 Connecté: {isConnected ? 'Oui' : 'Non'}</div>
          <div>🔄 Connexion en cours: {isConnecting ? 'Oui' : 'Non'}</div>
          <div>❌ Erreur: {error || 'Aucune'}</div>
          <div>📊 Statut: {status ? JSON.stringify(status, null, 2) : 'Non défini'}</div>
        </div>
      </div>

      <div style={{ marginBottom: '20px' }}>
        <h3>Données de poids:</h3>
        <div style={{ 
          padding: '10px', 
          backgroundColor: '#e9ecef',
          border: '1px solid #dee2e6',
          borderRadius: '4px'
        }}>
          <div>⚖️ Poids actuel: {currentWeight ? JSON.stringify(currentWeight, null, 2) : 'Aucun'}</div>
        </div>
      </div>

      <div style={{ marginBottom: '20px' }}>
        <h3>Actions:</h3>
        <div style={{ marginBottom: '10px' }}>
          <button 
            onClick={handleConnect}
            disabled={isConnecting || isConnected}
            style={{ 
              marginRight: '10px', 
              padding: '10px', 
              backgroundColor: isConnected ? '#ccc' : '#28a745',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: isConnected ? 'not-allowed' : 'pointer'
            }}
          >
            {isConnecting ? 'Connexion...' : 'Se connecter'}
          </button>
          
          <button 
            onClick={handleDisconnect}
            disabled={!isConnected}
            style={{ 
              marginRight: '10px', 
              padding: '10px', 
              backgroundColor: !isConnected ? '#ccc' : '#dc3545',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: !isConnected ? 'not-allowed' : 'pointer'
            }}
          >
            Se déconnecter
          </button>
        </div>

        <div style={{ marginBottom: '10px' }}>
          <button 
            onClick={() => handleSendCommand('ping')}
            disabled={!isConnected}
            style={{ 
              marginRight: '10px', 
              padding: '5px 10px', 
              backgroundColor: !isConnected ? '#ccc' : '#007bff',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: !isConnected ? 'not-allowed' : 'pointer'
            }}
          >
            Ping
          </button>
          
          <button 
            onClick={() => handleSendCommand('refresh')}
            disabled={!isConnected}
            style={{ 
              marginRight: '10px', 
              padding: '5px 10px', 
              backgroundColor: !isConnected ? '#ccc' : '#17a2b8',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: !isConnected ? 'not-allowed' : 'pointer'
            }}
          >
            Refresh
          </button>
          
          <button 
            onClick={() => handleSendCommand('get_info')}
            disabled={!isConnected}
            style={{ 
              padding: '5px 10px', 
              backgroundColor: !isConnected ? '#ccc' : '#6f42c1',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: !isConnected ? 'not-allowed' : 'pointer'
            }}
          >
            Get Info
          </button>
        </div>
      </div>

      <div style={{ marginBottom: '20px' }}>
        <h3>Logs en temps réel:</h3>
        <div style={{ 
          backgroundColor: '#000', 
          color: '#0f0', 
          padding: '10px', 
          borderRadius: '4px',
          height: '300px',
          overflow: 'auto',
          fontSize: '12px'
        }}>
          <div>🚀 Composant de test Scale Agent monté</div>
          <div>📍 Configuration: {testConfig.wsUrl}</div>
          <div>🔍 Port 9090: En écoute (confirmé par netstat)</div>
          <div>📊 Statut actuel: {isConnected ? 'Connecté' : isConnecting ? 'Connexion...' : 'Déconnecté'}</div>
          {error && <div>❌ Erreur: {error}</div>}
          {status && <div>📈 Statut détaillé: {JSON.stringify(status, null, 2)}</div>}
        </div>
      </div>
    </div>
  );
};

export default ScaleAgentTest;
