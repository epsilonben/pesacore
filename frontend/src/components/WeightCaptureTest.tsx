import React, { useState } from 'react';
import { useScaleAgent } from '../hooks/useScaleAgent';

/**
 * Composant de test simple pour vérifier le fonctionnement de useScaleAgent
 */
export const WeightCaptureTest: React.FC = () => {
  const [siteId] = useState('test-site');
  const [pontBasculeId] = useState('test-pont');

  // Utiliser le hook useScaleAgent
  const {
    isConnected,
    isConnecting,
    currentWeight,
    status,
    error,
    connect,
    disconnect,
    sendCommand
  } = useScaleAgent(siteId, pontBasculeId);

  // Configuration de test
  const testConfig = {
    pontBasculeId: 'test-pont',
    pontBasculeName: 'Pont de Test',
    siteId: 'test-site',
    wsUrl: 'ws://127.0.0.1:9090/weight',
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


  const handleConnect = async () => {
    try {
      await connect(testConfig);
    } catch (error) {
      console.error('❌ Erreur de connexion:', error);
    }
  };

  const handleDisconnect = () => {
    disconnect();
  };

  const handleRefresh = async () => {
    if (!isConnected) {
      console.warn('Scale Agent non connecté');
      return;
    }

    try {
      console.log('🔄 Envoi de la commande refresh...');
      const response = await sendCommand({
        action: 'refresh',
        data: { ticket_ref: "TEST-001" }
      });
      console.log('✅ Réponse refresh:', response);
    } catch (error) {
      console.error('❌ Erreur refresh:', error);
    }
  };

  return (
    <div style={{ padding: '20px', fontFamily: 'monospace' }}>
      <h2>🧪 Test WeightCapture - useScaleAgent</h2>
      
      <div style={{ marginBottom: '20px' }}>
        <h3>État de la connexion:</h3>
        <div>🟢 Connecté: {isConnected ? 'Oui' : 'Non'}</div>
        <div>🔄 Connexion en cours: {isConnecting ? 'Oui' : 'Non'}</div>
        <div>❌ Erreur: {error || 'Aucune'}</div>
      </div>

      <div style={{ marginBottom: '20px' }}>
        <h3>Données de poids:</h3>
        <div>📊 Poids actuel: {currentWeight ? JSON.stringify(currentWeight, null, 2) : 'Aucun'}</div>
        <div>📈 Statut: {JSON.stringify(status, null, 2)}</div>
      </div>

      <div style={{ marginBottom: '20px' }}>
        <h3>Actions:</h3>
        <button 
          onClick={handleConnect}
          disabled={isConnecting || isConnected}
          style={{ 
            marginRight: '10px', 
            padding: '10px', 
            backgroundColor: isConnected ? '#ccc' : '#4CAF50',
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
            backgroundColor: !isConnected ? '#ccc' : '#f44336',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: !isConnected ? 'not-allowed' : 'pointer'
          }}
        >
          Se déconnecter
        </button>
        
        <button 
          onClick={handleRefresh}
          disabled={!isConnected}
          style={{ 
            padding: '10px', 
            backgroundColor: !isConnected ? '#ccc' : '#2196F3',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: !isConnected ? 'not-allowed' : 'pointer'
          }}
        >
          Rafraîchir
        </button>
      </div>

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
        <h3>Logs en temps réel:</h3>
        <div style={{ 
          backgroundColor: '#000', 
          color: '#0f0', 
          padding: '10px', 
          borderRadius: '4px',
          height: '200px',
          overflow: 'auto',
          fontSize: '12px'
        }}>
          <div>🚀 Composant de test monté</div>
          <div>📊 Site ID: {siteId}</div>
          <div>📊 Pont Bascule ID: {pontBasculeId}</div>
          <div>📊 Configuration: {JSON.stringify(testConfig, null, 2)}</div>
        </div>
      </div>
    </div>
  );
};

export default WeightCaptureTest;
