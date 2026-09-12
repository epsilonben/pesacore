import React, { useState, useEffect, useMemo } from 'react';
import { MagnifyingGlassIcon, MapPinIcon } from '@heroicons/react/24/outline';
import villesService, { Ville } from '@/services/villesService';

interface VilleSelectorProps {
  value?: string;
  onChange: (ville: string) => void;
  placeholder?: string;
  className?: string;
  showRegion?: boolean;
  showType?: boolean;
  filterByRegion?: string;
  filterByType?: 'Ville' | 'Commune' | 'Capitale';
  disabled?: boolean;
  required?: boolean;
  label?: string;
  error?: string;
}

const VilleSelector: React.FC<VilleSelectorProps> = ({
  value,
  onChange,
  placeholder = "Sélectionner une ville...",
  className = "",
  showRegion = true,
  showType = false,
  filterByRegion,
  filterByType,
  disabled = false,
  required = false,
  label,
  error
}) => {
  const [villes, setVilles] = useState<Ville[]>([]);
  const [loading, setLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [isOpen, setIsOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');

  // Charger les villes au montage du composant
  useEffect(() => {
    loadVilles();
  }, [filterByRegion, filterByType]);

  const loadVilles = async () => {
    setLoading(true);
    setErrorMessage(null);
    
    try {
      let villesData: Ville[];
      
      if (filterByRegion && filterByType) {
        // Filtrer par région et type
        const villesByRegion = await villesService.getVillesByRegion(filterByRegion);
        villesData = villesByRegion.filter(ville => ville.type === filterByType);
      } else if (filterByRegion) {
        // Filtrer par région seulement
        villesData = await villesService.getVillesByRegion(filterByRegion);
      } else if (filterByType) {
        // Filtrer par type seulement
        villesData = await villesService.getVillesByType(filterByType);
      } else {
        // Toutes les villes
        villesData = await villesService.getAllVilles();
      }
      
      setVilles(villesData);
    } catch (error) {
      console.error('Erreur lors du chargement des villes:', error);
      setErrorMessage('Erreur lors du chargement des villes');
    } finally {
      setLoading(false);
    }
  };

  // Filtrer les villes selon la recherche
  const filteredVilles = useMemo(() => {
    if (!searchQuery) return villes;
    
    const query = searchQuery.toLowerCase();
    return villes.filter(ville => 
      ville.nom.toLowerCase().includes(query) ||
      ville.region.toLowerCase().includes(query)
    );
  }, [villes, searchQuery]);

  // Trouver la ville sélectionnée
  const selectedVille = useMemo(() => {
    return villes.find(ville => ville.nom === value);
  }, [villes, value]);

  const handleVilleSelect = (ville: Ville) => {
    onChange(ville.nom);
    setIsOpen(false);
    setSearchQuery('');
  };

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setSearchQuery(e.target.value);
    if (!isOpen) setIsOpen(true);
  };

  const handleInputFocus = () => {
    setIsOpen(true);
  };

  const handleInputBlur = () => {
    // Délai pour permettre le clic sur une option
    setTimeout(() => setIsOpen(false), 200);
  };

  const clearSelection = () => {
    onChange('');
    setSearchQuery('');
  };

  return (
    <div className={`relative ${className}`}>
      {label && (
        <label className="block text-sm font-medium text-gray-700 mb-1">
          {label}
          {required && <span className="text-red-500 ml-1">*</span>}
        </label>
      )}
      
      <div className="relative">
        <div className="relative">
          <input
            type="text"
            value={isOpen ? searchQuery : (selectedVille?.nom || '')}
            onChange={handleInputChange}
            onFocus={handleInputFocus}
            onBlur={handleInputBlur}
            placeholder={placeholder}
            disabled={disabled}
            className={`
              w-full px-3 py-2 pr-10 border rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500
              ${error || errorMessage ? 'border-red-300' : 'border-gray-300'}
              ${disabled ? 'bg-gray-100 cursor-not-allowed' : 'bg-white'}
            `}
          />
          
          <div className="absolute inset-y-0 right-0 flex items-center pr-3">
            {loading ? (
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
            ) : (
              <MagnifyingGlassIcon className="h-4 w-4 text-gray-400" />
            )}
          </div>
          
          {value && !disabled && (
            <button
              type="button"
              onClick={clearSelection}
              className="absolute inset-y-0 right-8 flex items-center pr-2 text-gray-400 hover:text-gray-600"
            >
              <span className="text-lg">×</span>
            </button>
          )}
        </div>

        {/* Dropdown */}
        {isOpen && (
          <div className="absolute z-50 w-full mt-1 bg-white border border-gray-300 rounded-md shadow-lg max-h-60 overflow-auto">
            {errorMessage ? (
              <div className="px-3 py-2 text-sm text-red-600">
                {errorMessage}
              </div>
            ) : filteredVilles.length === 0 ? (
              <div className="px-3 py-2 text-sm text-gray-500">
                {searchQuery ? 'Aucune ville trouvée' : 'Aucune ville disponible'}
              </div>
            ) : (
              filteredVilles.map((ville) => (
                <button
                  key={ville.nom}
                  type="button"
                  onClick={() => handleVilleSelect(ville)}
                  className={`
                    w-full px-3 py-2 text-left text-sm hover:bg-gray-100 focus:bg-gray-100 focus:outline-none
                    ${value === ville.nom ? 'bg-blue-50 text-blue-700' : 'text-gray-900'}
                  `}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center">
                      <MapPinIcon className="h-4 w-4 text-gray-400 mr-2" />
                      <span className="font-medium">{ville.nom}</span>
                    </div>
                    <div className="text-xs text-gray-500">
                      {showRegion && ville.region}
                      {showRegion && showType && ' • '}
                      {showType && ville.type}
                    </div>
                  </div>
                </button>
              ))
            )}
          </div>
        )}
      </div>

      {(error || errorMessage) && (
        <p className="mt-1 text-sm text-red-600">
          {error || errorMessage}
        </p>
      )}
    </div>
  );
};

export default VilleSelector;
