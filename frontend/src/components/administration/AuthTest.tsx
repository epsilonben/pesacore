import React, { useState } from 'react';
import { CheckCircleIcon, XCircleIcon, ClockIcon } from '@heroicons/react/24/outline';
import apiService from '../../services/api';
import { TEST_CREDENTIALS } from '../../config/test-credentials';

const AuthTest: React.FC = () => {
  const [status, setStatus] = useState<'idle' | 'testing' | 'success' | 'error'>('idle');
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState<string>('');

  const testAuth = async () => {
    setStatus('testing');
    setError('');
    setResult(null);

    try {
             // Test de connexion
       const loginResponse = await apiService.post('/auth/login/', TEST_CREDENTIALS);
      
       // Test de récupération du profil
       const profileResponse = await apiService.get('/auth/user-profile/');
      
      setResult({
        login: loginResponse,
        profile: profileResponse
      });
      setStatus('success');
    } catch (err) {
      console.error('❌ Erreur d\'authentification:', err);
      setError(err instanceof Error ? err.message : 'Erreur inconnue');
      setStatus('error');
    }
  };

  const getStatusIcon = () => {
    switch (status) {
      case 'testing':
        return <ClockIcon className="h-5 w-5 text-yellow-500" />;
      case 'success':
        return <CheckCircleIcon className="h-5 w-5 text-green-500" />;
      case 'error':
        return <XCircleIcon className="h-5 w-5 text-red-500" />;
      default:
        return null;
    }
  };

  const getStatusText = () => {
    switch (status) {
      case 'testing':
        return 'Test en cours...';
      case 'success':
        return 'Authentification réussie !';
      case 'error':
        return 'Erreur d\'authentification';
      default:
        return 'Prêt pour le test';
    }
  };

  return (
    <div className="bg-white shadow rounded-lg p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-medium text-gray-900">Test d'Authentification</h3>
        <div className="flex items-center space-x-2">
          {getStatusIcon()}
          <span className={`text-sm font-medium ${
            status === 'success' ? 'text-green-600' :
            status === 'error' ? 'text-red-600' :
            status === 'testing' ? 'text-yellow-600' :
            'text-gray-500'
          }`}>
            {getStatusText()}
          </span>
        </div>
      </div>

      <div className="mb-4">
        <p className="text-sm text-gray-600 mb-2">
          Teste la connexion avec les identifiants de test :
        </p>
        <div className="bg-gray-50 p-3 rounded-md">
          <p className="text-sm font-mono">
            <span className="text-gray-500">Username:</span> {TEST_CREDENTIALS.username}
          </p>
          <p className="text-sm font-mono">
            <span className="text-gray-500">Password:</span> {TEST_CREDENTIALS.password}
          </p>
        </div>
      </div>

      <button
        onClick={testAuth}
        disabled={status === 'testing'}
        className={`w-full px-4 py-2 rounded-md font-medium ${
          status === 'testing'
            ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
            : 'bg-blue-600 text-white hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2'
        }`}
      >
        {status === 'testing' ? 'Test en cours...' : 'Tester l\'Authentification'}
      </button>

      {error && (
        <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-md">
          <p className="text-sm text-red-800">{error}</p>
        </div>
      )}

      {result && (
        <div className="mt-4 space-y-4">
          <div className="p-3 bg-green-50 border border-green-200 rounded-md">
            <h4 className="text-sm font-medium text-green-800 mb-2">Connexion réussie :</h4>
            <pre className="text-xs text-green-700 overflow-auto">
              {JSON.stringify(result.login, null, 2)}
            </pre>
          </div>
          
          <div className="p-3 bg-blue-50 border border-blue-200 rounded-md">
            <h4 className="text-sm font-medium text-blue-800 mb-2">Profil utilisateur :</h4>
            <pre className="text-xs text-blue-700 overflow-auto">
              {JSON.stringify(result.profile, null, 2)}
            </pre>
          </div>
        </div>
      )}
    </div>
  );
};

export default AuthTest;
