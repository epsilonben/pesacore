import React, { useState } from 'react';
import VilleSelector from './VilleSelector';
import { useVilles } from '@/hooks/useVilles';

interface FormData {
  villeOrigine: string;
  villeDestination: string;
  region: string;
  typeVille: 'Ville' | 'Commune' | 'Capitale' | '';
}

const VilleFormExample: React.FC = () => {
  const [formData, setFormData] = useState<FormData>({
    villeOrigine: '',
    villeDestination: '',
    region: '',
    typeVille: ''
  });

  const { villes, regions, loading, error, refresh } = useVilles();

  const handleInputChange = (field: keyof FormData, value: string) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    console.log('Données du formulaire:', formData);
    // Ici vous pouvez traiter les données du formulaire
  };

  const handleReset = () => {
    setFormData({
      villeOrigine: '',
      villeDestination: '',
      region: '',
      typeVille: ''
    });
  };

  return (
    <div className="max-w-2xl mx-auto p-6 bg-white rounded-lg shadow-md">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">
        Exemple d'utilisation des villes de Côte d'Ivoire
      </h2>

      {/* Statistiques */}
      <div className="mb-6 p-4 bg-gray-50 rounded-lg">
        <h3 className="text-lg font-semibold text-gray-800 mb-3">Statistiques</h3>
        <div className="grid grid-cols-2 gap-4 text-sm">
          <div>
            <span className="font-medium">Total des villes:</span>
            <span className="ml-2 text-blue-600">{villes.length}</span>
          </div>
          <div>
            <span className="font-medium">Régions:</span>
            <span className="ml-2 text-blue-600">{regions.length}</span>
          </div>
          <div>
            <span className="font-medium">Statut:</span>
            <span className={`ml-2 ${loading ? 'text-yellow-600' : error ? 'text-red-600' : 'text-green-600'}`}>
              {loading ? 'Chargement...' : error ? 'Erreur' : 'Chargé'}
            </span>
          </div>
          <div>
            <button
              type="button"
              onClick={refresh}
              className="text-blue-600 hover:text-blue-800 underline"
            >
              Actualiser
            </button>
          </div>
        </div>
      </div>

      {/* Formulaire */}
      <form onSubmit={handleSubmit} className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Ville d'origine */}
          <div>
            <VilleSelector
              label="Ville d'origine"
              value={formData.villeOrigine}
              onChange={(value) => handleInputChange('villeOrigine', value)}
              placeholder="Sélectionner la ville d'origine..."
              showRegion={true}
              showType={true}
              required
            />
          </div>

          {/* Ville de destination */}
          <div>
            <VilleSelector
              label="Ville de destination"
              value={formData.villeDestination}
              onChange={(value) => handleInputChange('villeDestination', value)}
              placeholder="Sélectionner la ville de destination..."
              showRegion={true}
              showType={true}
              required
            />
          </div>
        </div>

        {/* Filtres */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Filtre par région */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Filtrer par région
            </label>
            <select
              value={formData.region}
              onChange={(e) => handleInputChange('region', e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="">Toutes les régions</option>
              {regions.map(region => (
                <option key={region} value={region}>
                  {region}
                </option>
              ))}
            </select>
          </div>

          {/* Filtre par type */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Filtrer par type
            </label>
            <select
              value={formData.typeVille}
              onChange={(e) => handleInputChange('typeVille', e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="">Tous les types</option>
              <option value="Ville">Ville</option>
              <option value="Commune">Commune</option>
              <option value="Capitale">Capitale</option>
            </select>
          </div>
        </div>

        {/* Sélecteurs avec filtres */}
        {(formData.region || formData.typeVille) && (
          <div className="p-4 bg-blue-50 rounded-lg">
            <h4 className="text-sm font-medium text-blue-800 mb-3">
              Sélecteurs avec filtres appliqués:
            </h4>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <VilleSelector
                label="Ville (filtrée par région)"
                value=""
                onChange={() => {}}
                placeholder="Villes de la région sélectionnée..."
                filterByRegion={formData.region || undefined}
                showRegion={false}
                showType={true}
              />
              <VilleSelector
                label="Ville (filtrée par type)"
                value=""
                onChange={() => {}}
                placeholder="Villes du type sélectionné..."
                filterByType={formData.typeVille as 'Ville' | 'Commune' | 'Capitale' || undefined}
                showRegion={true}
                showType={false}
              />
            </div>
          </div>
        )}

        {/* Boutons */}
        <div className="flex justify-end space-x-4">
          <button
            type="button"
            onClick={handleReset}
            className="px-4 py-2 text-sm font-medium text-gray-700 bg-gray-100 border border-gray-300 rounded-md hover:bg-gray-200 focus:outline-none focus:ring-2 focus:ring-gray-500"
          >
            Réinitialiser
          </button>
          <button
            type="submit"
            className="px-4 py-2 text-sm font-medium text-white bg-blue-600 border border-transparent rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            Soumettre
          </button>
        </div>
      </form>

      {/* Affichage des données sélectionnées */}
      {(formData.villeOrigine || formData.villeDestination) && (
        <div className="mt-6 p-4 bg-gray-50 rounded-lg">
          <h4 className="text-sm font-medium text-gray-800 mb-2">
            Données sélectionnées:
          </h4>
          <pre className="text-xs text-gray-600 overflow-auto">
            {JSON.stringify(formData, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
};

export default VilleFormExample;
