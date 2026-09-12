import React, { useState } from 'react';
import { 
  MagnifyingGlassIcon, 
  ExclamationTriangleIcon,
  CheckCircleIcon,
  XCircleIcon,
  ArrowPathIcon
} from '@heroicons/react/24/outline';

interface TestResult {
  endpoint: string;
  status: number | null;
  error: string | null;
  success: boolean;
}

const AuthTestComponent: React.FC = () => {
  const [isTesting, setIsTesting] = useState(false);
  const [results, setResults] = useState<TestResult[]>([]);
  const [testCredentials, setTestCredentials] = useState({
    username: 'test',
    password: 'test'
  });

  const endpoints = [
    '/auth/login/',
    '/auth/signin/',
    '/login/',
    '/signin/',
    '/auth/',
    '/health/',
    '/'
  ];

  const testEndpoints = async () => {
    setIsTesting(true);
    setResults([]);
    
    const newResults: TestResult[] = [];
    
    for (const endpoint of endpoints) {
      try {
        console.log(`🧪 Test de l'endpoint: ${endpoint}`);
        
        const response = await fetch(`https://api.local.ci/api/v1${endpoint}`, {
          method: 'POST',
          headers: { 
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'User-Agent': 'Pesacore/2.1.0'
          },
          body: JSON.stringify(testCredentials)
        });
        
        const result: TestResult = {
          endpoint,
          status: response.status,
          error: null,
          success: response.ok
        };
        
        newResults.push(result);
        console.log(`✅ ${endpoint}: ${response.status} ${response.statusText}`);
        
      } catch (error: any) {
        const result: TestResult = {
          endpoint,
          status: null,
          error: error.message || 'Erreur réseau',
          success: false
        };
        
        newResults.push(result);
        console.error(`❌ ${endpoint}: Erreur`, error);
      }
    }
    
    setResults(newResults);
    setIsTesting(false);
  };

  const testConnectivity = async () => {
    setIsTesting(true);
    
    try {
      // Test de connectivité basique
      const response = await fetch('https://api.local.ci/api/v1/health/', {
        method: 'GET',
        headers: { 'Accept': 'application/json' }
      });
      
      console.log('🌐 Test de connectivité:', response.status);
      
      if (response.ok) {
        const data = await response.json();
        console.log('📡 Données de santé:', data);
      }
      
    } catch (error) {
      console.error('❌ Erreur de connectivité:', error);
    } finally {
      setIsTesting(false);
    }
  };

  const getStatusIcon = (result: TestResult) => {
    if (result.success) {
      return <CheckCircleIcon className="h-5 w-5 text-green-500" />;
    } else if (result.status === 401) {
      return <ExclamationTriangleIcon className="h-5 w-5 text-yellow-500" />;
    } else {
      return <XCircleIcon className="h-5 w-5 text-red-500" />;
    }
  };

  const getStatusColor = (result: TestResult) => {
    if (result.success) {
      return 'bg-green-50 border-green-200 text-green-800';
    } else if (result.status === 401) {
      return 'bg-yellow-50 border-yellow-200 text-yellow-800';
    } else {
      return 'bg-red-50 border-red-200 text-red-800';
    }
  };

  return (
    <div className="bg-white rounded-xl shadow-sm p-6">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-medium text-dark-black">🔐 Diagnostic d'Authentification</h3>
          <p className="text-sm text-gray-600">Test des endpoints et de la connectivité API</p>
        </div>
        <div className="flex space-x-3">
          <button
            onClick={testConnectivity}
            disabled={isTesting}
            className="inline-flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium bg-blue-100 text-blue-700 hover:bg-blue-200 transition-colors disabled:opacity-50"
          >
            <ArrowPathIcon className="h-4 w-4" />
            Test Connectivité
          </button>
          <button
            onClick={testEndpoints}
            disabled={isTesting}
            className="inline-flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium bg-teal-100 text-orange-700 hover:bg-orange-200 transition-colors disabled:opacity-50"
          >
            <MagnifyingGlassIcon className="h-4 w-4" />
            Tester Endpoints
          </button>
        </div>
      </div>

      {/* Configuration des identifiants de test */}
      <div className="mb-6 p-4 bg-gray-50 rounded-lg">
        <h4 className="text-sm font-medium text-gray-700 mb-3">Identifiants de Test</h4>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-xs text-gray-600 mb-1">Username</label>
            <input
              type="text"
              value={testCredentials.username}
              onChange={(e) => setTestCredentials(prev => ({ ...prev, username: e.target.value }))}
              className="w-full px-3 py-2 text-sm border border-gray-300 rounded-md focus:ring-2 focus:ring-signal-teal focus:border-signal-teal"
            />
          </div>
          <div>
            <label className="block text-xs text-gray-600 mb-1">Password</label>
            <input
              type="password"
              value={testCredentials.password}
              onChange={(e) => setTestCredentials(prev => ({ ...prev, password: e.target.value }))}
              className="w-full px-3 py-2 text-sm border border-gray-300 rounded-md focus:ring-2 focus:ring-signal-teal focus:border-signal-teal"
            />
          </div>
        </div>
      </div>

      {/* Résultats des tests */}
      {results.length > 0 && (
        <div className="space-y-3">
          <h4 className="text-sm font-medium text-gray-700">Résultats des Tests</h4>
          
          {results.map((result, index) => (
            <div
              key={index}
              className={`flex items-center justify-between p-3 rounded-lg border ${getStatusColor(result)}`}
            >
              <div className="flex items-center space-x-3">
                {getStatusIcon(result)}
                <div>
                  <span className="text-sm font-medium">{result.endpoint}</span>
                  {result.status && (
                    <span className="ml-2 text-xs">
                      Status: {result.status}
                    </span>
                  )}
                </div>
              </div>
              
              <div className="text-right">
                {result.success ? (
                  <span className="text-xs font-medium text-green-700">✅ Succès</span>
                ) : result.status === 401 ? (
                  <span className="text-xs font-medium text-yellow-700">⚠️ Non autorisé</span>
                ) : (
                  <span className="text-xs font-medium text-red-700">❌ Erreur</span>
                )}
                {result.error && (
                  <div className="text-xs text-red-600 mt-1">{result.error}</div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Indicateur de chargement */}
      {isTesting && (
        <div className="flex items-center justify-center py-8">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-signal-teal"></div>
          <span className="ml-3 text-gray-600">Test en cours...</span>
        </div>
      )}

      {/* Informations de diagnostic */}
      <div className="mt-6 p-4 bg-blue-50 rounded-lg">
        <h4 className="text-sm font-medium text-blue-700 mb-2">💡 Informations de Diagnostic</h4>
        <div className="text-xs text-blue-600 space-y-1">
          <p>• <strong>URL de base :</strong> https://api.local.ci/api/v1</p>
          <p>• <strong>Endpoint principal :</strong> /auth/login/</p>
          <p>• <strong>Format attendu :</strong> {`{"username": "...", "password": "..."}`}</p>
          <p>• <strong>Status 401 :</strong> Identifiants incorrects ou endpoint invalide</p>
        </div>
      </div>

      {/* Actions recommandées */}
      <div className="mt-4 p-4 bg-yellow-50 rounded-lg">
        <h4 className="text-sm font-medium text-yellow-700 mb-2">🚀 Actions Recommandées</h4>
        <div className="text-xs text-yellow-600 space-y-1">
          <p>1. Vérifier la connectivité réseau vers api.local.ci</p>
          <p>2. Confirmer que l'API est démarrée et accessible</p>
          <p>3. Vérifier les identifiants de test dans la base de données</p>
          <p>4. Consulter les logs du serveur API</p>
        </div>
      </div>
    </div>
  );
};

export default AuthTestComponent;
