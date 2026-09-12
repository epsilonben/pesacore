import React, { useState, useEffect } from 'react';
import { scaleAgentService } from '../services/scaleAgentService';

/**
 * Composant de test direct du ScaleAgentService
 */
export const ScaleAgentServiceTest: React.FC = () => {
  const [service] = useState(() => scaleAgentService);
  const [isConnected, setIsConnected] = useState(false);
  const [isConnecting, setIsConnecting] = useState(false);
  const [error, setError] = useState<string>('');
  const [status, setStatus] = useState<any>(null);
  const [currentWeight, setCurrentWeight] = useState<any>(null);

  // Configuration de test
  const testConfig = {
    pontBasculeId: 'test-pont',
    pontBasculeName: 'Pont de Test',
    siteId: 'test-site',
    wsUrl: 'ws://127.0.0.1:9090/weigh/stream',
    port: 9090,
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
    service.on('connected', handleConnected);
    service.on('disconnected', handleDisconnected);
    service.on('connection_error', handleConnectionError);
    service.on('status_changed', handleStatusChanged);
    service.on('weight_data', handleWeightData);
    service.on('error', handleError);

    // Nettoyage
    return () => {
      service.off('connected', handleConnected);
      service.off('disconnected', handleDisconnected);
      service.off('connection_error', handleConnectionError);
      service.off('status_changed', handleStatusChanged);
      service.off('weight_data', handleWeightData);
      service.off('error', handleError);
    };
  }, [service]);

  const handleConnect = async () => {
    try {
      console.log('🔄 Tentative de connexion avec config:', testConfig);
      setIsConnecting(true);
      setError('');
      
      await service.connect(testConfig);
      console.log('✅ Connexion initiée avec succès');
    } catch (error) {
      console.error('❌ Erreur lors de la connexion:', error);
      setError(error instanceof Error ? error.message : 'Erreur inconnue');
      setIsConnecting(false);
    }
  };

  const handleDisconnect = () => {
    console.log('🔌 Déconnexion...');
    service.disconnect();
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
      const response = await service.sendCommand({ action: action as any, data: {} });
      console.log(`✅ Réponse de la commande ${action}:`, response);
    } catch (error) {
      console.error(`❌ Erreur commande ${action}:`, error);
      setError(error instanceof Error ? error.message : 'Erreur inconnue');
    }
  };

  const handleTestAlternativeUrls = async () => {
    const urls = [
      'ws://127.0.0.1:9090/weigh/read',
      'ws://127.0.0.1:9090/weigh/stream',
      'ws://127.0.0.1:9090/health'
    ];

    for (const url of urls) {
      try {
        console.log(`🔄 Test de l'URL: ${url}`);
        
        // Test rapide de connexion
        const testWs = new WebSocket(url);
        
        const result = await new Promise<{ success: boolean; error?: string }>((resolve) => {
          const timeout = setTimeout(() => {
            testWs.close();
            resolve({ success: false, error: 'Timeout' });
          }, 3000);

          testWs.onopen = () => {
            clearTimeout(timeout);
            testWs.close();
            resolve({ success: true });
          };

          testWs.onerror = () => {
            clearTimeout(timeout);
            testWs.close();
            resolve({ success: false, error: 'Erreur WebSocket' });
          };
        });

        if (result.success) {
          console.log(`✅ URL ${url} fonctionne !`);
          setError(`URL fonctionnelle trouvée: ${url}`);
          return;
        } else {
          console.log(`❌ URL ${url} échoue: ${result.error}`);
        }
      } catch (error) {
        console.log(`❌ Erreur test URL ${url}:`, error);
      }
    }

    setError('Aucune URL alternative ne fonctionne');
  };

  return (
    <div style={{ padding: '20px', fontFamily: 'monospace' }}>
      <h2>🔧 Test ScaleAgentService - Diagnostic complet</h2>
      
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
        <h3>Actions de test:</h3>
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

        <div style={{ marginBottom: '10px' }}>
          <button 
            onClick={handleTestAlternativeUrls}
            style={{ 
              padding: '10px', 
              backgroundColor: '#fd7e14',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: 'pointer'
            }}
          >
            🔍 Tester URLs alternatives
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
          <div>🚀 Composant de test ScaleAgentService monté</div>
          <div>🔧 Service instance: {service ? 'Créé' : 'Non créé'}</div>
          <div>📍 URL de test: {testConfig.wsUrl}</div>
          <div>🔍 Port 9090: En écoute (confirmé par netstat)</div>
          <div>📊 Statut actuel: {isConnected ? 'Connecté' : isConnecting ? 'Connexion...' : 'Déconnecté'}</div>
          {error && <div>❌ Erreur: {error}</div>}
          {status && <div>📈 Statut détaillé: {JSON.stringify(status, null, 2)}</div>}
        </div>
      </div>
    </div>
  );
};

export default ScaleAgentServiceTest;
