import React, { useState } from 'react';

const ServiceDebugger: React.FC = () => {
  const [debugInfo, setDebugInfo] = useState<string>('');

  const testAuthHeaders = () => {
    setDebugInfo('');
    
    console.log('🔍 Test des headers d\'authentification...');
    
    try {
      // Simuler la méthode getAuthHeaders du service
      const token = localStorage.getItem('access_token') || sessionStorage.getItem('access_token');
      const headers: HeadersInit = {
        'Content-Type': 'application/json',
      };
      
      if (token) {
        headers['Authorization'] = `Bearer ${token}`;
      }
      
      console.log('  Headers générés:', headers);
      console.log('  Token utilisé:', token ? token.substring(0, 20) + '...' : 'Aucun');
      
      // Tester la construction de l'URL
      const baseUrl = 'http://localhost:8000/api/v1';
      const endpoint = '/weighing/api/ponts-bascule/';
      const fullUrl = `${baseUrl}${endpoint}`;
      
      console.log('  URL construite:', fullUrl);
      
      setDebugInfo(`✅ Headers: ${JSON.stringify(headers, null, 2)}\nURL: ${fullUrl}`);
      
    } catch (error) {
      console.error('  Erreur lors du test:', error);
      setDebugInfo(`❌ Erreur: ${error}`);
    }
  };

  const testDirectFetch = async () => {
    setDebugInfo('');
    
    console.log('🧪 Test direct de fetch avec les headers...');
    
    try {
      const token = localStorage.getItem('access_token') || sessionStorage.getItem('access_token');
      
      if (!token) {
        setDebugInfo('❌ Aucun token disponible pour le test');
        return;
      }
      
      const headers = {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json',
      };
      
      console.log('  Headers utilisés:', headers);
      console.log('  Token:', token.substring(0, 20) + '...');
      
      const response = await fetch('http://localhost:8000/api/v1/weighing/api/ponts-bascule/', {
        headers,
      });
      
      console.log('  Réponse reçue:');
      console.log('    Status:', response.status);
      console.log('    Headers:', Object.fromEntries(response.headers.entries()));
      
      if (response.ok) {
        const data = await response.json();
        console.log('    Données:', data);
        setDebugInfo(`✅ Fetch direct OK - Status: ${response.status} - ${data.length || 0} ponts bascule`);
      } else {
        const errorText = await response.text();
        console.log('    Erreur:', errorText);
        setDebugInfo(`❌ Fetch direct erreur - Status: ${response.status} - ${errorText}`);
      }
      
    } catch (error) {
      console.error('  Erreur lors du fetch:', error);
      setDebugInfo(`❌ Erreur fetch: ${error}`);
    }
  };

  return (
    <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
      <h3 className="text-lg font-medium text-green-800 mb-3">🔧 Débogueur de Service</h3>
      
      <div className="space-y-3">
        <button
          onClick={testAuthHeaders}
          className="w-full bg-green-600 text-white px-3 py-2 rounded-md hover:bg-green-700"
        >
          Tester Headers d'Auth
        </button>
        
        <button
          onClick={testDirectFetch}
          className="w-full bg-green-700 text-white px-3 py-2 rounded-md hover:bg-green-800"
        >
          Tester Fetch Direct
        </button>
      </div>
      
      {debugInfo && (
        <div className="mt-3 p-2 bg-white rounded border">
          <pre className="text-xs text-gray-700 whitespace-pre-wrap">{debugInfo}</pre>
        </div>
      )}
      
      <div className="mt-3 text-xs text-green-700">
        <p>💡 Vérifiez la console pour les logs détaillés</p>
      </div>
    </div>
  );
};

export default ServiceDebugger;
