import React, { useState, useEffect } from 'react';

const TokenDebugger: React.FC = () => {
  const [localStorageData, setLocalStorageData] = useState<Record<string, string>>({});
  const [sessionStorageData, setSessionStorageData] = useState<Record<string, string>>({});

  useEffect(() => {
    inspectStorage();
  }, []);

  const inspectStorage = () => {
    // Inspecter localStorage
    const localData: Record<string, string> = {};
    for (let i = 0; i < localStorage.length; i++) {
      const key = localStorage.key(i);
      if (key) {
        localData[key] = localStorage.getItem(key) || '';
      }
    }
    setLocalStorageData(localData);

    // Inspecter sessionStorage
    const sessionData: Record<string, string> = {};
    for (let i = 0; i < sessionStorage.length; i++) {
      const key = sessionStorage.key(i);
      if (key) {
        sessionData[key] = sessionStorage.getItem(key) || '';
      }
    }
    setSessionStorageData(sessionData);
  };

  const testToken = (token: string, source: string) => {
    if (!token) return;
    
    try {
      // Décoder le JWT pour voir son contenu
      const parts = token.split('.');
      if (parts.length === 3) {
        const payload = JSON.parse(atob(parts[1]));
        console.log(`🔍 Token de ${source}:`, {
          token: token.substring(0, 20) + '...',
          payload,
          expiresAt: new Date(payload.exp * 1000).toLocaleString(),
          isExpired: Date.now() > payload.exp * 1000
        });
        alert(`Token de ${source}:\nExpire: ${new Date(payload.exp * 1000).toLocaleString()}\nExpiré: ${Date.now() > payload.exp * 1000 ? 'OUI' : 'NON'}`);
      }
    } catch (error) {
      console.error(`Erreur décodage token de ${source}:`, error);
    }
  };

  const clearStorage = () => {
    localStorage.clear();
    sessionStorage.clear();
    inspectStorage();
    alert('Storage vidé !');
  };

  return (
    <div className="bg-white p-6 rounded-lg shadow-md max-w-4xl mx-auto">
      <h2 className="text-2xl font-bold mb-6 text-gray-800">🔍 Debug des Tokens d'Authentification</h2>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* localStorage */}
        <div className="bg-blue-50 p-4 rounded-lg">
          <h3 className="text-lg font-semibold mb-3 text-blue-800">📦 localStorage</h3>
          <div className="space-y-2">
            {Object.entries(localStorageData).map(([key, value]) => (
              <div key={key} className="bg-white p-3 rounded border">
                <div className="font-medium text-gray-700">{key}</div>
                <div className="text-sm text-gray-600 break-all">
                  {value.length > 50 ? value.substring(0, 50) + '...' : value}
                </div>
                {key.includes('token') && (
                  <button
                    onClick={() => testToken(value, `localStorage.${key}`)}
                    className="mt-2 px-3 py-1 bg-blue-500 text-white text-xs rounded hover:bg-blue-600"
                  >
                    Tester Token
                  </button>
                )}
              </div>
            ))}
            {Object.keys(localStorageData).length === 0 && (
              <div className="text-gray-500">Aucune donnée dans localStorage</div>
            )}
          </div>
        </div>

        {/* sessionStorage */}
        <div className="bg-green-50 p-4 rounded-lg">
          <h3 className="text-lg font-semibold mb-3 text-green-800">💾 sessionStorage</h3>
          <div className="space-y-2">
            {Object.entries(sessionStorageData).map(([key, value]) => (
              <div key={key} className="bg-white p-3 rounded border">
                <div className="font-medium text-gray-700">{key}</div>
                <div className="text-sm text-gray-600 break-all">
                  {value.length > 50 ? value.substring(0, 50) + '...' : value}
                </div>
                {key.includes('token') && (
                  <button
                    onClick={() => testToken(value, `sessionStorage.${key}`)}
                    className="mt-2 px-3 py-1 bg-green-500 text-white text-xs rounded hover:bg-green-600"
                  >
                    Tester Token
                  </button>
                )}
              </div>
            ))}
            {Object.keys(sessionStorageData).length === 0 && (
              <div className="text-gray-500">Aucune donnée dans sessionStorage</div>
            )}
          </div>
        </div>
      </div>

      <div className="mt-6 flex gap-4">
        <button
          onClick={inspectStorage}
          className="px-4 py-2 bg-gray-500 text-white rounded hover:bg-gray-600"
        >
          🔄 Actualiser
        </button>
        <button
          onClick={clearStorage}
          className="px-4 py-2 bg-red-500 text-white rounded hover:bg-red-600"
        >
          🗑️ Vider Storage
        </button>
      </div>

      <div className="mt-6 bg-yellow-50 p-4 rounded-lg">
        <h3 className="font-semibold text-yellow-800 mb-2">💡 Informations importantes :</h3>
        <ul className="text-sm text-yellow-700 space-y-1">
          <li>• <strong>access_token</strong> : Token principal pour l'API (JWT)</li>
          <li>• <strong>refresh_token</strong> : Token pour renouveler l'access_token</li>
          <li>• <strong>auth_token</strong> : Clé non standard, vérifiez sa validité</li>
          <li>• Les tokens JWT expirent automatiquement (généralement 15-60 minutes)</li>
        </ul>
      </div>
    </div>
  );
};

export default TokenDebugger;
