import React, { useState, useEffect } from 'react';
import optionsService from '@/services/optionsService';

const OptionsServiceTest: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<any>(null);
  const [error, setError] = useState<string>('');

  const testService = async () => {
    setLoading(true);
    setError('');
    
    try {
      const options = await optionsService.getAllOptions();
      setResults(options);
    } catch (err: any) {
      setError(err.message || 'Erreur inconnue');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    testService();
  }, []);

  return (
    <div className="p-6 bg-white rounded-lg shadow-lg">
      <h2 className="text-xl font-bold mb-4">Test du Service d'Options</h2>
      
      {loading && (
        <div className="flex items-center justify-center py-8">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
          <span className="ml-2">Chargement des options...</span>
        </div>
      )}

      {error && (
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
          <strong>Erreur:</strong> {error}
        </div>
      )}

      {results && (
        <div className="space-y-4">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="bg-blue-50 p-3 rounded">
              <div className="text-sm font-medium text-blue-800">Véhicules</div>
              <div className="text-2xl font-bold text-blue-600">{results.vehicules.length}</div>
            </div>
            <div className="bg-green-50 p-3 rounded">
              <div className="text-sm font-medium text-green-800">Remorques</div>
              <div className="text-2xl font-bold text-green-600">{results.remorques.length}</div>
            </div>
            <div className="bg-yellow-50 p-3 rounded">
              <div className="text-sm font-medium text-yellow-800">Chauffeurs</div>
              <div className="text-2xl font-bold text-yellow-600">{results.chauffeurs.length}</div>
            </div>
            <div className="bg-purple-50 p-3 rounded">
              <div className="text-sm font-medium text-purple-800">Convoyeurs</div>
              <div className="text-2xl font-bold text-purple-600">{results.convoyeurs.length}</div>
            </div>
            <div className="bg-indigo-50 p-3 rounded">
              <div className="text-sm font-medium text-indigo-800">Clients</div>
              <div className="text-2xl font-bold text-indigo-600">{results.clients.length}</div>
            </div>
            <div className="bg-pink-50 p-3 rounded">
              <div className="text-sm font-medium text-pink-800">Fournisseurs</div>
              <div className="text-2xl font-bold text-pink-600">{results.fournisseurs.length}</div>
            </div>
            <div className="bg-orange-50 p-3 rounded">
              <div className="text-sm font-medium text-orange-800">Transporteurs</div>
              <div className="text-2xl font-bold text-orange-600">{results.transporteurs.length}</div>
            </div>
            <div className="bg-teal-50 p-3 rounded">
              <div className="text-sm font-medium text-teal-800">Exportateurs</div>
              <div className="text-2xl font-bold text-teal-600">{results.exportateurs.length}</div>
            </div>
          </div>

          <div className="mt-6">
            <h3 className="text-lg font-semibold mb-2">Exemples d'options:</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {results.vehicules.length > 0 && (
                <div className="bg-gray-50 p-3 rounded">
                  <div className="font-medium text-gray-800">Véhicule:</div>
                  <div className="text-sm text-gray-600">{results.vehicules[0].label}</div>
                </div>
              )}
              {results.chauffeurs.length > 0 && (
                <div className="bg-gray-50 p-3 rounded">
                  <div className="font-medium text-gray-800">Chauffeur:</div>
                  <div className="text-sm text-gray-600">{results.chauffeurs[0].label}</div>
                </div>
              )}
            </div>
          </div>

          <button
            onClick={testService}
            className="mt-4 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors"
          >
            <i className="fas fa-refresh mr-2"></i>
            Recharger les options
          </button>
        </div>
      )}
    </div>
  );
};

export default OptionsServiceTest;
