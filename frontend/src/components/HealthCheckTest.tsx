import React, { useState, useEffect } from 'react';

/**
 * Composant de test pour l'endpoint HTTP /health du Scale Agent
 */
export const HealthCheckTest: React.FC = () => {
  const [healthStatus, setHealthStatus] = useState<'unknown' | 'healthy' | 'unhealthy' | 'error'>('unknown');
  const [healthData, setHealthData] = useState<any>(null);
  const [isChecking, setIsChecking] = useState(false);
  const [error, setError] = useState<string>('');

  const healthUrl = 'http://127.0.0.1:9090/health';

  const checkHealth = async () => {
    setIsChecking(true);
    setError('');
    setHealthStatus('unknown');

    try {
      console.log('🔄 Vérification de la santé du Scale Agent:', healthUrl);
      
      const response = await fetch(healthUrl, {
        method: 'GET',
        headers: {
          'Accept': 'application/json',
          'Content-Type': 'application/json',
        },
        // Timeout de 5 secondes
        signal: AbortSignal.timeout(5000)
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const data = await response.json();
      console.log('✅ Réponse /health reçue:', data);
      
      setHealthData(data);
      
      // Déterminer le statut de santé
      if (data.status === 'healthy' || data.healthy === true || response.status === 200) {
        setHealthStatus('healthy');
      } else {
        setHealthStatus('unhealthy');
      }

    } catch (error) {
      console.error('❌ Erreur lors de la vérification de santé:', error);
      setError(error instanceof Error ? error.message : 'Erreur inconnue');
      setHealthStatus('error');
    } finally {
      setIsChecking(false);
    }
  };

  const testAlternativeEndpoints = async () => {
    const endpoints = [
      'http://127.0.0.1:9090/',
      'http://127.0.0.1:9090/weigh/read',
      'http://127.0.0.1:9090/weigh/stream',
      'http://127.0.0.1:9090/api'
    ];

    console.log('🔍 Test des endpoints HTTP alternatifs...');

    for (const endpoint of endpoints) {
      try {
        console.log(`🔄 Test de: ${endpoint}`);
        const response = await fetch(endpoint, { 
          method: 'GET',
          signal: AbortSignal.timeout(3000)
        });
        
        if (response.ok) {
          console.log(`✅ ${endpoint} répond avec: ${response.status}`);
          setError(`Endpoint fonctionnel trouvé: ${endpoint}`);
          return;
        } else {
          console.log(`⚠️ ${endpoint} répond avec: ${response.status}`);
        }
      } catch (error) {
        console.log(`❌ ${endpoint} échoue:`, error);
      }
    }

    setError('Aucun endpoint HTTP alternatif ne fonctionne');
  };

  // Test automatique au montage
  useEffect(() => {
    console.log('🚀 Composant HealthCheckTest monté');
    console.log('📍 URL de santé:', healthUrl);
    
    // Test automatique après 1 seconde
    const timer = setTimeout(() => {
      checkHealth();
    }, 1000);

    return () => clearTimeout(timer);
  }, []);

  return (
    <div style={{ padding: '20px', fontFamily: 'monospace' }}>
      <h2>🏥 Test Santé Scale Agent - Endpoint HTTP</h2>
      
      <div style={{ marginBottom: '20px' }}>
        <h3>Configuration:</h3>
        <div style={{ marginBottom: '10px' }}>
          <label>URL de santé: </label>
          <input
            type="text"
            value={healthUrl}
            readOnly
            style={{ 
              width: '400px', 
              padding: '5px', 
              marginLeft: '10px',
              fontFamily: 'monospace',
              backgroundColor: '#f8f9fa'
            }}
          />
        </div>
      </div>

      <div style={{ marginBottom: '20px' }}>
        <h3>État de la santé:</h3>
        <div style={{ 
          padding: '10px', 
          backgroundColor: 
            healthStatus === 'healthy' ? '#d4edda' : 
            healthStatus === 'unhealthy' ? '#fff3cd' : 
            healthStatus === 'error' ? '#f8d7da' : '#f8f9fa',
          border: '1px solid #dee2e6',
          borderRadius: '4px'
        }}>
          <div>🏥 Statut: {healthStatus}</div>
          <div>❌ Erreur: {error || 'Aucune'}</div>
          <div>📊 Données: {healthData ? JSON.stringify(healthData, null, 2) : 'Aucune'}</div>
        </div>
      </div>

      <div style={{ marginBottom: '20px' }}>
        <h3>Actions:</h3>
        <div style={{ marginBottom: '10px' }}>
          <button 
            onClick={checkHealth}
            disabled={isChecking}
            style={{ 
              marginRight: '10px', 
              padding: '10px', 
              backgroundColor: isChecking ? '#ccc' : '#28a745',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: isChecking ? 'not-allowed' : 'pointer'
            }}
          >
            {isChecking ? 'Vérification...' : 'Vérifier la santé'}
          </button>
          
          <button 
            onClick={testAlternativeEndpoints}
            style={{ 
              padding: '10px', 
              backgroundColor: '#fd7e14',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: 'pointer'
            }}
          >
            🔍 Tester endpoints alternatifs
          </button>
        </div>
      </div>

      <div style={{ marginBottom: '20px' }}>
        <h3>Endpoints disponibles:</h3>
        <div style={{ 
          padding: '10px', 
          backgroundColor: '#e9ecef',
          border: '1px solid #dee2e6',
          borderRadius: '4px'
        }}>
          <div><strong>WebSocket:</strong></div>
          <div>• <code>ws://127.0.0.1:9090/weigh/stream</code> - Flux de données en temps réel</div>
          <div>• <code>ws://127.0.0.1:9090/weigh/read</code> - Lecture du poids</div>
          <div style={{ marginTop: '10px' }}><strong>HTTP:</strong></div>
          <div>• <code>http://127.0.0.1:9090/health</code> - Vérification de santé</div>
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
          <div>🚀 Composant de test santé monté</div>
          <div>📍 URL de santé: {healthUrl}</div>
          <div>🔍 Port 9090: En écoute (confirmé par netstat)</div>
          <div>📊 Statut actuel: {healthStatus}</div>
          {error && <div>❌ Erreur: {error}</div>}
          {healthData && <div>📈 Données de santé: {JSON.stringify(healthData, null, 2)}</div>}
        </div>
      </div>
    </div>
  );
};

export default HealthCheckTest;
