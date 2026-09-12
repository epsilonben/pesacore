import React, { useState, useEffect } from 'react';

const TestAuth: React.FC = () => {
  const [username, setUsername] = useState('admin');
  const [password, setPassword] = useState('admin123');
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [tokenInfo, setTokenInfo] = useState<string>('');

  // Vérifier le token au chargement et à chaque changement
  useEffect(() => {
    checkToken();
  }, []);

  const checkToken = () => {
    const token = localStorage.getItem('access_token');
    const sessionToken = sessionStorage.getItem('access_token');
    
    console.log('🔍 Vérification des tokens:');
    console.log('  localStorage access_token:', token ? 'Présent' : 'Absent');
    console.log('  sessionStorage access_token:', sessionToken ? 'Présent' : 'Absent');
    
    if (token) {
      console.log('  Token localStorage:', token.substring(0, 20) + '...');
      setTokenInfo(`localStorage: ${token.substring(0, 20)}...`);
    } else if (sessionToken) {
      console.log('  Token sessionStorage:', sessionToken.substring(0, 20) + '...');
      setTokenInfo(`sessionStorage: ${sessionToken.substring(0, 20)}...`);
    } else {
      setTokenInfo('Aucun token trouvé');
    }
  };

  const handleLogin = async () => {
    setLoading(true);
    setMessage('');
    
    console.log('🚀 Tentative de connexion...');
    console.log('  Username:', username);
    console.log('  Password:', password ? '***' : 'Vide');
    console.log('  URL:', 'http://localhost:8000/api/v1/auth/login/');
    
    try {
      const response = await fetch('http://localhost:8000/api/v1/auth/login/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ username, password }),
      });

      console.log('📡 Réponse reçue:');
      console.log('  Status:', response.status);
      console.log('  Headers:', Object.fromEntries(response.headers.entries()));

      const data = await response.json();
      console.log('  Body:', data);
      
      if (response.ok) {
        console.log('✅ Connexion réussie !');
        
        // Vérifier la structure de la réponse
        if (data.access_token) {
          console.log('  Access token trouvé:', data.access_token.substring(0, 20) + '...');
          
          // Sauvegarder le token
          localStorage.setItem('access_token', data.access_token);
          console.log('  Token sauvegardé dans localStorage');
          
          // Vérifier que le token a bien été sauvegardé
          const savedToken = localStorage.getItem('access_token');
          console.log('  Token vérifié après sauvegarde:', savedToken ? 'OK' : 'ERREUR');
          
          setMessage(`✅ Connexion réussie ! Token sauvegardé. Utilisateur: ${data.user?.username || 'N/A'}`);
        } else if (data.access) {
          console.log('  Access token trouvé (clé "access"):', data.access.substring(0, 20) + '...');
          
          // Sauvegarder le token avec la clé "access"
          localStorage.setItem('access_token', data.access);
          console.log('  Token sauvegardé dans localStorage');
          
          setMessage(`✅ Connexion réussie ! Token sauvegardé. Utilisateur: ${data.user?.username || 'N/A'}`);
        } else {
          console.log('  Aucun token trouvé dans la réponse');
          setMessage('⚠️ Connexion réussie mais pas de token reçu');
        }
        
        // Mettre à jour l'affichage du token
        checkToken();
      } else {
        console.log('❌ Erreur de connexion');
        setMessage(`❌ Erreur de connexion: ${data.message || data.error || 'Erreur inconnue'}`);
      }
    } catch (error) {
      console.error('❌ Erreur réseau:', error);
      setMessage(`❌ Erreur réseau: ${error}`);
    } finally {
      setLoading(false);
    }
  };

  const handleTestAPI = async () => {
    const token = localStorage.getItem('access_token') || sessionStorage.getItem('access_token');
    
    console.log('🧪 Test de l\'API avec token:');
    console.log('  Token disponible:', token ? 'Oui' : 'Non');
    
    if (!token) {
      setMessage('❌ Aucun token disponible. Connectez-vous d\'abord.');
      return;
    }

    console.log('  Token utilisé:', token.substring(0, 20) + '...');
    console.log('  URL API:', 'http://localhost:8000/api/v1/weighing/api/ponts-bascule/');

    setLoading(true);
    setMessage('');
    
    try {
      const response = await fetch('http://localhost:8000/api/v1/weighing/api/ponts-bascule/', {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      });

      console.log('📡 Réponse API:');
      console.log('  Status:', response.status);
      console.log('  Headers:', Object.fromEntries(response.headers.entries()));

      if (response.ok) {
        const data = await response.json();
        console.log('  Données reçues:', data);
        setMessage(`✅ API accessible ! ${data.length || 0} ponts bascule trouvés.`);
      } else {
        const errorData = await response.text();
        console.log('  Erreur API:', errorData);
        setMessage(`❌ Erreur API: ${response.status} - ${errorData}`);
      }
    } catch (error) {
      console.error('❌ Erreur réseau API:', error);
      setMessage(`❌ Erreur réseau: ${error}`);
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    console.log('🚪 Déconnexion...');
    
    const token = localStorage.getItem('access_token');
    if (token) {
      console.log('  Token supprimé de localStorage');
      localStorage.removeItem('access_token');
    }
    
    const sessionToken = sessionStorage.getItem('access_token');
    if (sessionToken) {
      console.log('  Token supprimé de sessionStorage');
      sessionStorage.removeItem('access_token');
    }
    
    setMessage('✅ Token supprimé. Déconnecté.');
    checkToken();
  };

  const handleClearTokens = () => {
    console.log('🧹 Nettoyage de tous les tokens...');
    localStorage.clear();
    sessionStorage.clear();
    setMessage('✅ Tous les tokens ont été supprimés.');
    checkToken();
  };

  return (
    <div className="p-6 bg-white rounded-lg shadow-md max-w-md mx-auto">
      <h2 className="text-xl font-bold mb-4">🔐 Test d'Authentification</h2>
      
      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700">Nom d'utilisateur</label>
          <input
            type="text"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
          />
        </div>
        
        <div>
          <label className="block text-sm font-medium text-gray-700">Mot de passe</label>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
          />
        </div>
        
        <div className="flex space-x-2">
          <button
            onClick={handleLogin}
            disabled={loading}
            className="flex-1 bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 disabled:opacity-50"
          >
            {loading ? 'Connexion...' : 'Se connecter'}
          </button>
          
          <button
            onClick={handleTestAPI}
            disabled={loading}
            className="flex-1 bg-green-600 text-white px-4 py-2 rounded-md hover:bg-green-700 disabled:opacity-50"
          >
            {loading ? 'Test...' : 'Tester API'}
          </button>
        </div>
        
        <div className="flex space-x-2">
          <button
            onClick={handleLogout}
            className="flex-1 bg-red-600 text-white px-4 py-2 rounded-md hover:bg-red-700"
          >
            Se déconnecter
          </button>
          
          <button
            onClick={handleClearTokens}
            className="flex-1 bg-gray-600 text-white px-4 py-2 rounded-md hover:bg-gray-700"
          >
            Nettoyer
          </button>
        </div>
      </div>
      
      {message && (
        <div className="mt-4 p-3 rounded-md bg-gray-100">
          <p className="text-sm">{message}</p>
        </div>
      )}
      
      <div className="mt-4 p-3 bg-blue-50 rounded-md">
        <h3 className="text-sm font-medium text-blue-800 mb-2">État des Tokens:</h3>
        <div className="text-xs text-blue-700 space-y-1">
          <p>localStorage: {localStorage.getItem('access_token') ? '✅ Présent' : '❌ Absent'}</p>
          <p>sessionStorage: {sessionStorage.getItem('access_token') ? '✅ Présent' : '❌ Absent'}</p>
          <p>Token actuel: {tokenInfo}</p>
        </div>
      </div>
      
      <div className="mt-4 text-xs text-gray-500">
        <p>💡 Ouvrez la console du navigateur pour voir les logs détaillés</p>
      </div>
    </div>
  );
};

export default TestAuth;
