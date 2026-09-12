import React, { useState, useEffect } from 'react';
import { useScaleAgent } from '../hooks/useScaleAgent';
import { pontBasculeService } from '../services/pontBasculeService';

/**
 * Composant de débogage pour afficher la configuration utilisée
 */
export const ConfigurationDebug: React.FC = () => {
  const [debugInfo, setDebugInfo] = useState<any>({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string>('');

  const {
    isConnected,
    isConnecting,
    status,
    error: hookError,
    pontsBascule,
    selectedPontBascule,
    loading: hookLoading
  } = useScaleAgent();

  const debugConfiguration = async () => {
    setLoading(true);
    setError('');
    
    try {
      console.log('🔍 Début du débogage de configuration...');
      
      const info: any = {
        timestamp: new Date().toISOString(),
        hook: {
          isConnected,
          isConnecting,
          error: hookError,
          loading: hookLoading,
          status: JSON.stringify(status, null, 2)
        },
        pontsBascule: {
          count: pontsBascule.length,
          selected: selectedPontBascule ? {
            id: selectedPontBascule.id,
            name: selectedPontBascule.name,
            scaleAgentConfig: selectedPontBascule.scaleAgentConfig
          } : null
        }
      };

      // Vérifier la configuration de chaque pont bascule
      if (pontsBascule.length > 0) {
        info.pontsBascule.details = await Promise.all(
          pontsBascule.map(async (pont) => {
            try {
              const config = await pontBasculeService.getScaleAgentConfig(pont.id);
              return {
                id: pont.id,
                name: pont.name,
                hasConfig: !!pont.scaleAgentConfig,
                configFromPont: pont.scaleAgentConfig,
                configFromService: config,
                defaultConfig: pontBasculeService.generateDefaultScaleAgentConfig(
                  pont.name,
                  pont.siteId || 'unknown',
                  pont.id
                )
              };
            } catch (error) {
              return {
                id: pont.id,
                name: pont.name,
                error: error instanceof Error ? error.message : 'Erreur inconnue'
              };
            }
          })
        );
      }

      // Vérifier les configurations par défaut
      info.defaultConfigs = {
        pontBasculeService: pontBasculeService.generateDefaultScaleAgentConfig(
          'Test Pont',
          'test-site',
          'test-id'
        )
      };

      console.log('🔍 Informations de débogage collectées:', info);
      setDebugInfo(info);
      
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Erreur inconnue';
      console.error('❌ Erreur lors du débogage:', error);
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  // Débogage automatique au montage
  useEffect(() => {
    console.log('🚀 Composant ConfigurationDebug monté');
    console.log('🔍 État initial:', {
      isConnected,
      isConnecting,
      pontsBascule: pontsBascule.length,
      selectedPontBascule: selectedPontBascule?.id
    });
    
    // Débogage automatique après 2 secondes
    const timer = setTimeout(() => {
      debugConfiguration();
    }, 2000);

    return () => clearTimeout(timer);
  }, []);

  // Débogage automatique quand les ponts bascule changent
  useEffect(() => {
    if (pontsBascule.length > 0) {
      console.log('🔍 Ponts bascule chargés, débogage automatique...');
      debugConfiguration();
    }
  }, [pontsBascule]);

  return (
    <div style={{ padding: '20px', fontFamily: 'monospace' }}>
      <h2>🔍 Debug Configuration Scale Agent</h2>
      
      <div style={{ marginBottom: '20px' }}>
        <h3>Actions:</h3>
        <button 
          onClick={debugConfiguration}
          disabled={loading}
          style={{ 
            padding: '10px', 
            backgroundColor: loading ? '#ccc' : '#28a745',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: loading ? 'not-allowed' : 'pointer'
          }}
        >
          {loading ? 'Débogage...' : '🔍 Déboguer la configuration'}
        </button>
      </div>

      <div style={{ marginBottom: '20px' }}>
        <h3>État du hook:</h3>
        <div style={{ 
          padding: '10px', 
          backgroundColor: '#f8f9fa',
          border: '1px solid #dee2e6',
          borderRadius: '4px'
        }}>
          <div>🟢 Connecté: {isConnected ? 'Oui' : 'Non'}</div>
          <div>🔄 Connexion en cours: {isConnecting ? 'Oui' : 'Non'}</div>
          <div>❌ Erreur: {hookError || 'Aucune'}</div>
          <div>📊 Loading: {hookLoading ? 'Oui' : 'Non'}</div>
          <div>🏗️ Ponts bascule: {pontsBascule.length}</div>
          <div>🎯 Pont sélectionné: {selectedPontBascule?.name || 'Aucun'}</div>
        </div>
      </div>

      {error && (
        <div style={{ marginBottom: '20px' }}>
          <h3>❌ Erreur de débogage:</h3>
          <div style={{ 
            padding: '10px', 
            backgroundColor: '#f8d7da',
            border: '1px solid #f5c6cb',
            borderRadius: '4px',
            color: '#721c24'
          }}>
            {error}
          </div>
        </div>
      )}

      {Object.keys(debugInfo).length > 0 && (
        <div style={{ marginBottom: '20px' }}>
          <h3>📊 Informations de débogage:</h3>
          <div style={{ 
            padding: '10px', 
            backgroundColor: '#e9ecef',
            border: '1px solid #dee2e6',
            borderRadius: '4px',
            maxHeight: '600px',
            overflow: 'auto'
          }}>
            <pre style={{ margin: 0, fontSize: '12px' }}>
              {JSON.stringify(debugInfo, null, 2)}
            </pre>
          </div>
        </div>
      )}

      <div style={{ marginBottom: '20px' }}>
        <h3>🔍 Logs en temps réel:</h3>
        <div style={{ 
          backgroundColor: '#000', 
          color: '#0f0', 
          padding: '10px', 
          borderRadius: '4px',
          height: '300px',
          overflow: 'auto',
          fontSize: '12px'
        }}>
          <div>🚀 Composant ConfigurationDebug monté</div>
          <div>🔍 État initial collecté</div>
          <div>📊 Ponts bascule: {pontsBascule.length}</div>
          <div>🎯 Pont sélectionné: {selectedPontBascule?.id || 'Aucun'}</div>
          <div>⚙️ Configuration sélectionnée: {selectedPontBascule?.scaleAgentConfig?.wsUrl || 'Non définie'}</div>
          {hookError && <div>❌ Erreur hook: {hookError}</div>}
          {error && <div>❌ Erreur débogage: {error}</div>}
        </div>
      </div>
    </div>
  );
};

export default ConfigurationDebug;
