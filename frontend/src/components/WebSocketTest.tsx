import React, { useState, useEffect } from 'react';

/**
 * Composant de test simple pour tester la connexion WebSocket
 */
export const WebSocketTest: React.FC = () => {
  const [wsStatus, setWsStatus] = useState<'disconnected' | 'connecting' | 'connected' | 'error'>('disconnected');
  const [wsError, setWsError] = useState<string>('');
  const [wsMessage, setWsMessage] = useState<string>('');
  const [wsUrl, setWsUrl] = useState('ws://127.0.0.1:9090/weigh/stream');
  const [ws, setWs] = useState<WebSocket | null>(null);

  const testWebSocket = () => {
    if (ws) {
      ws.close();
      setWs(null);
    }

    setWsStatus('connecting');
    setWsError('');
    setWsMessage('');

    try {
      console.log('🔄 Test de connexion WebSocket vers:', wsUrl);
      const newWs = new WebSocket(wsUrl);

      newWs.onopen = () => {
        console.log('✅ WebSocket connecté avec succès');
        setWsStatus('connected');
        setWsError('');
        
        // Envoyer un message de test
        newWs.send(JSON.stringify({ action: 'ping', data: {} }));
      };

      newWs.onmessage = (event) => {
        console.log('📨 Message reçu:', event.data);
        setWsMessage(event.data);
      };

      newWs.onerror = (error) => {
        console.error('❌ Erreur WebSocket:', error);
        setWsStatus('error');
        setWsError(`Erreur WebSocket: ${error}`);
      };

      newWs.onclose = (event) => {
        console.log('🔌 WebSocket fermé:', event.code, event.reason);
        setWsStatus('disconnected');
        if (event.code !== 1000) {
          setWsError(`Connexion fermée: ${event.code} - ${event.reason}`);
        }
      };

      setWs(newWs);

      // Timeout de sécurité
      setTimeout(() => {
        if (newWs.readyState === WebSocket.CONNECTING) {
          console.warn('⚠️ Timeout de connexion WebSocket');
          newWs.close();
          setWsStatus('error');
          setWsError('Timeout de connexion (5s)');
        }
      }, 5000);

    } catch (error) {
      console.error('❌ Erreur lors de la création du WebSocket:', error);
      setWsStatus('error');
      setWsError(`Erreur de création: ${error}`);
    }
  };

  const disconnect = () => {
    if (ws) {
      ws.close();
      setWs(null);
      setWsStatus('disconnected');
      setWsError('');
      setWsMessage('');
    }
  };

  const sendTestMessage = () => {
    if (ws && ws.readyState === WebSocket.OPEN) {
      const testMessage = {
        action: 'get_weight',
        data: { ticket_ref: 'TEST-001' }
      };
      console.log('📤 Envoi du message de test:', testMessage);
      ws.send(JSON.stringify(testMessage));
    }
  };

  // Test automatique au montage
  useEffect(() => {
    console.log('🚀 Composant WebSocketTest monté');
    console.log('📍 URL de test:', wsUrl);
    
    // Test automatique après 1 seconde
    const timer = setTimeout(() => {
      testWebSocket();
    }, 1000);

    return () => {
      clearTimeout(timer);
      if (ws) {
        ws.close();
      }
    };
  }, []);

  return (
    <div style={{ padding: '20px', fontFamily: 'monospace' }}>
      <h2>🔌 Test WebSocket - Scale Agent</h2>
      
      <div style={{ marginBottom: '20px' }}>
        <h3>Configuration:</h3>
        <div style={{ marginBottom: '10px' }}>
          <label>URL WebSocket: </label>
          <input
            type="text"
            value={wsUrl}
            onChange={(e) => setWsUrl(e.target.value)}
            style={{ 
              width: '400px', 
              padding: '5px', 
              marginLeft: '10px',
              fontFamily: 'monospace'
            }}
          />
        </div>
      </div>

      <div style={{ marginBottom: '20px' }}>
        <h3>État de la connexion:</h3>
        <div style={{ 
          padding: '10px', 
          backgroundColor: 
            wsStatus === 'connected' ? '#d4edda' : 
            wsStatus === 'connecting' ? '#fff3cd' : 
            wsStatus === 'error' ? '#f8d7da' : '#f8f9fa',
          border: '1px solid #dee2e6',
          borderRadius: '4px'
        }}>
          <div>🟢 Statut: {wsStatus}</div>
          <div>❌ Erreur: {wsError || 'Aucune'}</div>
          <div>📨 Dernier message: {wsMessage || 'Aucun'}</div>
        </div>
      </div>

      <div style={{ marginBottom: '20px' }}>
        <h3>Actions:</h3>
        <button 
          onClick={testWebSocket}
          disabled={wsStatus === 'connecting'}
          style={{ 
            marginRight: '10px', 
            padding: '10px', 
            backgroundColor: wsStatus === 'connecting' ? '#ccc' : '#28a745',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: wsStatus === 'connecting' ? 'not-allowed' : 'pointer'
          }}
        >
          {wsStatus === 'connecting' ? 'Connexion...' : 'Tester la connexion'}
        </button>
        
        <button 
          onClick={disconnect}
          disabled={wsStatus !== 'connected'}
          style={{ 
            marginRight: '10px', 
            padding: '10px', 
            backgroundColor: wsStatus !== 'connected' ? '#ccc' : '#dc3545',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: wsStatus !== 'connected' ? 'not-allowed' : 'pointer'
          }}
        >
          Déconnecter
        </button>
        
        <button 
          onClick={sendTestMessage}
          disabled={wsStatus !== 'connected'}
          style={{ 
            padding: '10px', 
            backgroundColor: wsStatus !== 'connected' ? '#ccc' : '#007bff',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: wsStatus !== 'connected' ? 'not-allowed' : 'pointer'
          }}
        >
          Envoyer message test
        </button>
      </div>

      <div style={{ marginBottom: '20px' }}>
        <h3>URLs alternatives à tester:</h3>
        <div style={{ marginBottom: '10px' }}>
          <button 
            onClick={() => setWsUrl('ws://127.0.0.1:9090/weigh/read')}
            style={{ 
              marginRight: '10px', 
              padding: '5px 10px', 
              backgroundColor: '#6c757d',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: 'pointer'
            }}
          >
            ws://127.0.0.1:9090/weigh/read
          </button>
          <button 
            onClick={() => setWsUrl('ws://127.0.0.1:9090/weigh/stream')}
            style={{ 
              marginRight: '10px', 
              padding: '5px 10px', 
              backgroundColor: '#6c757d',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: 'pointer'
            }}
          >
            ws://127.0.0.1:9090/weigh/stream
          </button>
          <button 
            onClick={() => setWsUrl('ws://127.0.0.1:9090/health')}
            style={{ 
              marginRight: '10px', 
              padding: '5px 10px', 
              backgroundColor: '#6c757d',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: 'pointer'
            }}
          >
            ws://127.0.0.1:9090/health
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
          height: '200px',
          overflow: 'auto',
          fontSize: '12px'
        }}>
          <div>🚀 Composant de test WebSocket monté</div>
          <div>📍 URL de test: {wsUrl}</div>
          <div>🔍 Port 9090: En écoute (confirmé par netstat)</div>
          <div>📊 Statut actuel: {wsStatus}</div>
          {wsError && <div>❌ Erreur: {wsError}</div>}
        </div>
      </div>
    </div>
  );
};

export default WebSocketTest;
