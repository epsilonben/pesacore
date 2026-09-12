import React, { useState, useEffect } from 'react';
import settingsService, { MotifRefoulement } from '@/services/settingsService';
import MotifRefoulementSelector from '@/components/MotifRefoulementSelector';
import MotifRefoulementDetails from '@/components/MotifRefoulementDetails';

const MotifsRefoulementPage: React.FC = () => {
  const [motifs, setMotifs] = useState<MotifRefoulement[]>([]);
  const [motifsByCategory, setMotifsByCategory] = useState<Record<string, MotifRefoulement[]>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string>('');
  const [selectedMotif, setSelectedMotif] = useState<string>('');
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState<string>('');
  const [selectedCriticite, setSelectedCriticite] = useState<string>('');

  useEffect(() => {
    loadMotifs();
  }, []);

  const loadMotifs = async () => {
    try {
      setLoading(true);
      setError('');
      
      const [allMotifs, motifsByCat] = await Promise.all([
        settingsService.getMotifsRefoulement(),
        settingsService.getMotifsRefoulementByCategorie()
      ]);
      
      setMotifs(allMotifs);
      setMotifsByCategory(motifsByCat);
    } catch (err) {
      console.error('Erreur lors du chargement des motifs:', err);
      setError('Erreur lors du chargement des motifs de refoulement');
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async (query: string) => {
    setSearchQuery(query);
    if (query.trim()) {
      try {
        const results = await settingsService.searchMotifsRefoulement(query);
        setMotifs(results);
      } catch (err) {
        console.error('Erreur lors de la recherche:', err);
      }
    } else {
      loadMotifs();
    }
  };

  const getCriticiteColor = (criticite: string) => {
    switch (criticite) {
      case 'Critique':
        return 'text-red-600 bg-red-100 border-red-200';
      case 'Haute':
        return 'text-signal-teal bg-teal-100 border-orange-200';
      case 'Moyenne':
        return 'text-yellow-600 bg-yellow-100 border-yellow-200';
      case 'Faible':
        return 'text-green-600 bg-green-100 border-green-200';
      default:
        return 'text-gray-600 bg-gray-100 border-gray-200';
    }
  };

  const getCriticiteIcon = (criticite: string) => {
    switch (criticite) {
      case 'Critique':
        return 'fas fa-exclamation-triangle';
      case 'Haute':
        return 'fas fa-exclamation-circle';
      case 'Moyenne':
        return 'fas fa-info-circle';
      case 'Faible':
        return 'fas fa-check-circle';
      default:
        return 'fas fa-info';
    }
  };

  const filteredMotifs = motifs.filter(motif => {
    const matchesSearch = !searchQuery || 
      motif.libelle.toLowerCase().includes(searchQuery.toLowerCase()) ||
      motif.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
      motif.categorie.toLowerCase().includes(searchQuery.toLowerCase());
    
    const matchesCategory = !selectedCategory || motif.categorie === selectedCategory;
    const matchesCriticite = !selectedCriticite || motif.criticite === selectedCriticite;
    
    return matchesSearch && matchesCategory && matchesCriticite;
  });

  const categories = Object.keys(motifsByCategory);
  const criticites = ['Critique', 'Haute', 'Moyenne', 'Faible'];

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-signal-teal mx-auto mb-4"></div>
          <p className="text-gray-600">Chargement des motifs de refoulement...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="bg-red-50 border border-red-200 rounded-lg p-6 max-w-md">
            <i className="fas fa-exclamation-triangle text-red-500 text-3xl mb-4"></i>
            <h2 className="text-lg font-medium text-red-800 mb-2">Erreur de chargement</h2>
            <p className="text-red-600">{error}</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 p-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Motifs de Refoulement</h1>
            <p className="text-gray-600 mt-1">
              {motifs.length} motifs disponibles • {categories.length} catégories
            </p>
          </div>
          <div className="flex items-center space-x-4">
            <button
              onClick={loadMotifs}
              className="px-4 py-2 bg-signal-teal text-white rounded-lg hover:bg-signal-teal-dark transition-colors"
            >
              <i className="fas fa-sync-alt mr-2"></i>
              Actualiser
            </button>
          </div>
        </div>
      </div>

      <div className="p-6">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Sidebar - Filtres et sélecteur */}
          <div className="space-y-6">
            {/* Sélecteur de motif */}
            <div className="bg-white rounded-lg shadow-sm p-4">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Sélectionner un motif</h3>
              <MotifRefoulementSelector
                selectedMotif={selectedMotif}
                onMotifChange={setSelectedMotif}
                showDescription={true}
                groupByCategory={true}
                className="w-full"
              />
            </div>

            {/* Filtres */}
            <div className="bg-white rounded-lg shadow-sm p-4">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Filtres</h3>
              
              {/* Recherche */}
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Recherche
                </label>
                <div className="relative">
                  <input
                    type="text"
                    placeholder="Rechercher un motif..."
                    value={searchQuery}
                    onChange={(e) => handleSearch(e.target.value)}
                    className="w-full px-3 py-2 pl-10 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-signal-teal"
                  />
                  <i className="fas fa-search absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400"></i>
                </div>
              </div>

              {/* Filtre par catégorie */}
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Catégorie
                </label>
                <select
                  value={selectedCategory}
                  onChange={(e) => setSelectedCategory(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-signal-teal"
                >
                  <option value="">Toutes les catégories</option>
                  {categories.map(category => (
                    <option key={category} value={category}>
                      {category} ({motifsByCategory[category]?.length || 0})
                    </option>
                  ))}
                </select>
              </div>

              {/* Filtre par criticité */}
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Criticité
                </label>
                <select
                  value={selectedCriticite}
                  onChange={(e) => setSelectedCriticite(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-signal-teal"
                >
                  <option value="">Tous les niveaux</option>
                  {criticites.map(criticite => (
                    <option key={criticite} value={criticite}>
                      {criticite}
                    </option>
                  ))}
                </select>
              </div>

              {/* Statistiques */}
              <div className="bg-gray-50 rounded-lg p-3">
                <h4 className="text-sm font-medium text-gray-700 mb-2">Statistiques</h4>
                <div className="space-y-1 text-sm">
                  <div className="flex justify-between">
                    <span>Total:</span>
                    <span className="font-medium">{filteredMotifs.length}</span>
                  </div>
                  {criticites.map(criticite => {
                    const count = filteredMotifs.filter(m => m.criticite === criticite).length;
                    return (
                      <div key={criticite} className="flex justify-between">
                        <span className="capitalize">{criticite.toLowerCase()}:</span>
                        <span className="font-medium">{count}</span>
                      </div>
                    );
                  })}
                </div>
              </div>
            </div>
          </div>

          {/* Contenu principal */}
          <div className="lg:col-span-2 space-y-6">
            {/* Détails du motif sélectionné */}
            {selectedMotif && (
              <MotifRefoulementDetails
                motifId={selectedMotif}
                showHeader={true}
              />
            )}

            {/* Liste des motifs */}
            <div className="bg-white rounded-lg shadow-sm">
              <div className="px-4 py-3 border-b border-gray-200">
                <h3 className="text-lg font-medium text-gray-900">
                  Liste des motifs ({filteredMotifs.length})
                </h3>
              </div>
              
              <div className="divide-y divide-gray-200">
                {filteredMotifs.map((motif) => (
                  <div
                    key={motif.id}
                    className={`p-4 hover:bg-gray-50 cursor-pointer transition-colors ${
                      selectedMotif === motif.id ? 'bg-teal-50 border-r-4 border-signal-teal' : ''
                    }`}
                    onClick={() => setSelectedMotif(motif.id)}
                  >
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <div className="flex items-center space-x-3 mb-2">
                          <h4 className="text-lg font-medium text-gray-900">{motif.libelle}</h4>
                          <span className="text-sm text-gray-500 font-mono">{motif.code}</span>
                        </div>
                        <p className="text-gray-600 mb-2">{motif.description}</p>
                        <div className="flex items-center space-x-4 text-sm text-gray-500">
                          <span className="flex items-center">
                            <i className="fas fa-tag mr-1"></i>
                            {motif.categorie}
                          </span>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2 ml-4">
                        <span className={`px-2 py-1 text-xs font-medium rounded-full border ${getCriticiteColor(motif.criticite)}`}>
                          <i className={`${getCriticiteIcon(motif.criticite)} mr-1`}></i>
                          {motif.criticite}
                        </span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              {filteredMotifs.length === 0 && (
                <div className="p-8 text-center text-gray-500">
                  <i className="fas fa-search text-3xl mb-4"></i>
                  <p>Aucun motif trouvé</p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MotifsRefoulementPage;
