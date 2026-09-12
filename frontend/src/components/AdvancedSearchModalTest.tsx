import React, { useState, useEffect } from 'react';
import AdvancedSearchModal from './AdvancedSearchModal';
import { HistoryFilters } from '@/services/historyService';
import historyService from '@/services/historyService';

const AdvancedSearchModalTest: React.FC = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [filters, setFilters] = useState<HistoryFilters>({
    search: '',
    produit: '',
    statut: '',
    type_pesee: '',
    date_from: '',
    date_to: '',
    vehicule: '',
    remorque: '',
    chauffeur: '',
    convoyeur: '',
    client: '',
    fournisseur: '',
    transporteur: '',
    exportateur: '',
    page: 1,
    page_size: 20
  });
  const [weighings, setWeighings] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string>('');

  const loadWeighings = async () => {
    setLoading(true);
    setError('');
    
    try {
      const response = await historyService.getPesees(filters);
      if (response.success) {
        setWeighings(response.data);
      } else {
        setError(response.message || 'Erreur lors du chargement');
      }
    } catch (err: any) {
      setError(err.message || 'Erreur inconnue');
    } finally {
      setLoading(false);
    }
  };

  const handleAdvancedSearch = (newFilters: HistoryFilters) => {
    setFilters(newFilters);
    loadWeighings();
  };

  useEffect(() => {
    loadWeighings();
  }, []);

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-6xl mx-auto">
        <h1 className="text-2xl font-bold mb-6">Test - Modal de Recherche Avancée avec Backend</h1>
        
        {/* Contrôles */}
        <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold">Contrôles de test</h2>
            <div className="flex space-x-3">
              <button
                onClick={() => setIsOpen(true)}
                className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
              >
                <i className="fas fa-search-plus mr-2"></i>
                Ouvrir recherche avancée
              </button>
              
              <button
                onClick={loadWeighings}
                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
              >
                <i className="fas fa-refresh mr-2"></i>
                Recharger
              </button>
            </div>
          </div>

          {/* Filtres actifs */}
          {Object.values(filters).some(value => value && value !== '' && value !== 1 && value !== 20) && (
            <div className="mb-4 p-3 bg-gray-50 rounded-lg">
              <div className="flex items-center justify-between">
                <div className="flex items-center text-sm text-gray-600">
                  <i className="fas fa-filter text-blue-500 mr-2"></i>
                  <span>Filtres actifs:</span>
                  <div className="ml-2 flex flex-wrap gap-2">
                    {filters.search && (
                      <span className="px-2 py-1 bg-blue-100 text-blue-800 rounded-full text-xs">
                        Recherche: {filters.search}
                      </span>
                    )}
                    {filters.produit && (
                      <span className="px-2 py-1 bg-green-100 text-green-800 rounded-full text-xs">
                        Produit: {filters.produit}
                      </span>
                    )}
                    {filters.statut && (
                      <span className="px-2 py-1 bg-yellow-100 text-yellow-800 rounded-full text-xs">
                        Statut: {filters.statut}
                      </span>
                    )}
                    {filters.date_from && filters.date_to && (
                      <span className="px-2 py-1 bg-purple-100 text-purple-800 rounded-full text-xs">
                        Période: {filters.date_from} - {filters.date_to}
                      </span>
                    )}
                  </div>
                </div>
                <button
                  onClick={() => {
                    setFilters({
                      search: '',
                      produit: '',
                      statut: '',
                      type_pesee: '',
                      date_from: '',
                      date_to: '',
                      vehicule: '',
                      remorque: '',
                      chauffeur: '',
                      convoyeur: '',
                      client: '',
                      fournisseur: '',
                      transporteur: '',
                      exportateur: '',
                      page: 1,
                      page_size: 20
                    });
                  }}
                  className="text-xs text-red-600 hover:text-red-800"
                >
                  <i className="fas fa-times mr-1"></i>Effacer tous les filtres
                </button>
              </div>
            </div>
          )}

          {/* Statistiques */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-blue-50 p-3 rounded">
              <div className="text-sm font-medium text-blue-800">Total des pesées</div>
              <div className="text-2xl font-bold text-blue-600">{weighings.length}</div>
            </div>
            <div className="bg-green-50 p-3 rounded">
              <div className="text-sm font-medium text-green-800">Chargement</div>
              <div className="text-2xl font-bold text-green-600">
                {loading ? (
                  <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-green-600"></div>
                ) : (
                  'Terminé'
                )}
              </div>
            </div>
            <div className="bg-yellow-50 p-3 rounded">
              <div className="text-sm font-medium text-yellow-800">Filtres actifs</div>
              <div className="text-2xl font-bold text-yellow-600">
                {Object.values(filters).filter(value => value && value !== '' && value !== 1 && value !== 20).length}
              </div>
            </div>
          </div>
        </div>

        {/* Résultats */}
        <div className="bg-white rounded-lg shadow-lg">
          <div className="p-4 border-b border-gray-200">
            <h3 className="text-lg font-semibold">Résultats de la recherche</h3>
            {error && (
              <div className="mt-2 p-3 bg-red-50 border border-red-200 text-red-700 rounded">
                <i className="fas fa-exclamation-circle mr-2"></i>
                {error}
              </div>
            )}
          </div>
          
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Référence
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Date
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Statut
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Produit
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Poids Brut
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {weighings.map((weighing, index) => (
                  <tr key={weighing.id || index} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-blue-600">
                      {historyService.getPeseeReference(weighing)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {new Date(weighing.date_heure).toLocaleDateString('fr-FR')}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-2 py-1 text-xs font-semibold rounded-full ${
                        weighing.statut === 'COMPLETEE' ? 'bg-green-100 text-green-800' :
                        weighing.statut === 'REFOULEE' ? 'bg-red-100 text-red-800' :
                        weighing.statut === 'EN_COURS' ? 'bg-yellow-100 text-yellow-800' :
                        'bg-gray-100 text-gray-800'
                      }`}>
                        {weighing.statut}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {weighing.produit || 'N/A'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {weighing.poids_brut ? `${weighing.poids_brut} kg` : 'N/A'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            
            {weighings.length === 0 && !loading && (
              <div className="text-center py-8 text-gray-500">
                <i className="fas fa-search text-4xl mb-4"></i>
                <p>Aucune pesée trouvée</p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Modal de recherche avancée */}
      <AdvancedSearchModal
        isOpen={isOpen}
        onClose={() => setIsOpen(false)}
        onApplyFilters={handleAdvancedSearch}
        currentFilters={filters}
        isLoading={loading}
        resultsCount={weighings.length}
      />
    </div>
  );
};

export default AdvancedSearchModalTest;
