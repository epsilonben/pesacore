import React, { useState, useEffect } from 'react';
import { Eye, RefreshCw, AlertCircle, CheckCircle } from 'lucide-react';

const AuthDebugger: React.FC = () => {
  const [authState, setAuthState] = useState({
    accessToken: null as string | null,
    refreshToken: null as string | null,
    tokenExpiry: null as string | null,
    isExpired: false,
    localStorageKeys: [] as string[],
  });

  const [isVisible, setIsVisible] = useState(false);

  const checkAuthState = () => {
    const accessToken = localStorage.getItem('access_token');
    const refreshToken = localStorage.getItem('refresh_token');
    
    // Vérifier tous les clés du localStorage
    const allKeys = [];
    for (let i = 0; i < localStorage.length; i++) {
      const key = localStorage.key(i);
      if (key) allKeys.push(key);
    }

    // Décoder le token JWT pour vérifier l'expiration
    let tokenExpiry = null;
    let isExpired = false;
    
    if (accessToken) {
      try {
        const payload = JSON.parse(atob(accessToken.split('.')[1]));
        tokenExpiry = new Date(payload.exp * 1000).toLocaleString('fr-FR');
        isExpired = Date.now() > payload.exp * 1000;
      } catch (error) {
        console.error('Erreur lors du décodage du token:', error);
      }
    }

    setAuthState({
      accessToken,
      refreshToken,
      tokenExpiry,
      isExpired,
      localStorageKeys: allKeys,
    });
  };

  useEffect(() => {
    checkAuthState();
  }, []);

  const refreshAuthState = () => {
    checkAuthState();
  };

  const clearTokens = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    checkAuthState();
  };

  if (!isVisible) {
    return (
      <button
        onClick={() => setIsVisible(true)}
        className="fixed bottom-4 right-4 bg-blue-600 text-white p-3 rounded-full shadow-lg hover:bg-blue-700 transition-colors z-50"
        title="Déboguer l'authentification"
      >
        <Eye className="w-5 h-5" />
      </button>
    );
  }

  return (
    <div className="fixed bottom-4 right-4 bg-white border border-gray-300 rounded-lg shadow-xl p-4 max-w-md z-50">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-gray-900">🔐 Debug Auth</h3>
        <div className="flex space-x-2">
          <button
            onClick={refreshAuthState}
            className="p-1 text-gray-600 hover:text-blue-600"
            title="Actualiser"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
          <button
            onClick={() => setIsVisible(false)}
            className="p-1 text-gray-600 hover:text-red-600"
            title="Fermer"
          >
            ×
          </button>
        </div>
      </div>

      <div className="space-y-3 text-sm">
        {/* Access Token */}
        <div className="flex items-center space-x-2">
          <span className="font-medium">Access Token:</span>
          {authState.accessToken ? (
            <CheckCircle className="w-4 h-4 text-green-600" />
          ) : (
            <AlertCircle className="w-4 h-4 text-red-600" />
          )}
        </div>
        
        {authState.accessToken && (
          <div className="bg-gray-100 p-2 rounded text-xs font-mono break-all">
            {authState.accessToken.substring(0, 50)}...
          </div>
        )}

        {/* Refresh Token */}
        <div className="flex items-center space-x-2">
          <span className="font-medium">Refresh Token:</span>
          {authState.refreshToken ? (
            <CheckCircle className="w-4 h-4 text-green-600" />
          ) : (
            <AlertCircle className="w-4 h-4 text-red-600" />
          )}
        </div>

        {/* Expiration */}
        {authState.tokenExpiry && (
          <div className="flex items-center space-x-2">
            <span className="font-medium">Expire le:</span>
            <span className={authState.isExpired ? 'text-red-600' : 'text-green-600'}>
              {authState.tokenExpiry}
            </span>
            {authState.isExpired && (
              <AlertCircle className="w-4 h-4 text-red-600" />
            )}
          </div>
        )}

        {/* LocalStorage Keys */}
        <div>
          <span className="font-medium">Clés localStorage:</span>
          <div className="mt-1 space-y-1">
            {authState.localStorageKeys.map((key) => (
              <div key={key} className="text-xs bg-gray-50 p-1 rounded">
                {key}
              </div>
            ))}
          </div>
        </div>

        {/* Actions */}
        <div className="flex space-x-2 pt-2">
          <button
            onClick={clearTokens}
            className="px-3 py-1 bg-red-600 text-white text-xs rounded hover:bg-red-700"
          >
            Effacer tokens
          </button>
          <button
            onClick={refreshAuthState}
            className="px-3 py-1 bg-blue-600 text-white text-xs rounded hover:bg-blue-700"
          >
            Actualiser
          </button>
        </div>
      </div>
    </div>
  );
};

export default AuthDebugger;
