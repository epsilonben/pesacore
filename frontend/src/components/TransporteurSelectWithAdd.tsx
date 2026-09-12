import React, { useState, useEffect } from 'react';
import { Transporteur } from '../types';
import weighingService from '../services/weighing';
// import AddTransporteurModal from './modals/AddTransporteurModal'; // Component not found
import { PlusIcon } from '@heroicons/react/24/outline';

interface TransporteurSelectWithAddProps {
  value: number | null;
  onChange: (value: number | null) => void;
  placeholder?: string;
  disabled?: boolean;
  required?: boolean;
  className?: string;
}

const TransporteurSelectWithAdd: React.FC<TransporteurSelectWithAddProps> = ({
  value,
  onChange,
  placeholder = "Sélectionner un transporteur",
  disabled = false,
  required = false,
  className = ""
}) => {
  const [transporteurs, setTransporteurs] = useState<Transporteur[]>([]);
  const [loading, setLoading] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [isOpen, setIsOpen] = useState(false);
  const [showAddModal, setShowAddModal] = useState(false);

  useEffect(() => {
    loadTransporteurs();
  }, []);

  const loadTransporteurs = async () => {
    try {
      setLoading(true);
      // page_size élevé pour récupérer tous les résultats
      const response = await weighingService.getTransporteurs({ page_size: 1000 });
      if (response && response.results) {
        setTransporteurs(response.results || []);
      }
    } catch (error) {
      console.error('Erreur lors du chargement des transporteurs:', error);
    } finally {
      setLoading(false);
    }
  };


  const filteredTransporteurs = transporteurs.filter(transporteur =>
    transporteur.nom.toLowerCase().includes(searchTerm.toLowerCase()) ||
    (transporteur.zone && transporteur.zone.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  const selectedTransporteur = transporteurs.find(t => t.id === value);

  const handleSelect = (transporteur: Transporteur) => {
    onChange(transporteur.id);
    setIsOpen(false);
    setSearchTerm('');
  };

  const handleClear = () => {
    onChange(null);
    setSearchTerm('');
  };

  return (
    <div className={`relative ${className}`}>
      {/* Bouton de sélection */}
      <button
        type="button"
        onClick={() => !disabled && setIsOpen(!isOpen)}
        disabled={disabled}
        className={`relative w-full bg-white border border-gray-300 rounded-md shadow-sm pl-3 pr-10 py-2 text-left cursor-default focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 sm:text-sm ${
          disabled ? 'bg-gray-100 cursor-not-allowed' : 'hover:bg-gray-50'
        }`}
      >
        <span className={`block truncate ${value ? 'text-gray-900' : 'text-gray-500'}`}>
          {selectedTransporteur ? `${selectedTransporteur.nom}${selectedTransporteur.zone ? ` - ${selectedTransporteur.zone}` : ''}` : placeholder}
        </span>
        <span className="absolute inset-y-0 right-0 flex items-center pr-2 pointer-events-none">
          <svg className="h-5 w-5 text-gray-400" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor">
            <path fillRule="evenodd" d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z" clipRule="evenodd" />
          </svg>
        </span>
      </button>

      {/* Dropdown */}
      {isOpen && (
        <div className="absolute z-10 mt-1 w-full bg-white shadow-lg max-h-60 rounded-md py-1 text-base ring-1 ring-black ring-opacity-5 overflow-auto focus:outline-none sm:text-sm">
          {/* Barre de recherche */}
          <div className="px-3 py-2 border-b border-gray-200">
            <input
              type="text"
              placeholder="Rechercher un transporteur..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
            />
          </div>

          {/* Bouton d'ajout */}
          <button
            onClick={() => {
              setShowAddModal(true);
              setIsOpen(false);
            }}
            className="w-full px-3 py-2 text-left text-sm text-blue-600 hover:bg-blue-50 hover:text-blue-700 border-b border-gray-200"
          >
            <PlusIcon className="inline h-4 w-4 mr-2" />
            Ajouter un nouveau transporteur
          </button>

          {/* Liste des transporteurs */}
          {loading ? (
            <div className="px-3 py-2 text-sm text-gray-500 text-center">
              Chargement...
            </div>
          ) : filteredTransporteurs.length === 0 ? (
            <div className="px-3 py-2 text-sm text-gray-500 text-center">
              {searchTerm ? 'Aucun transporteur trouvé' : 'Aucun transporteur disponible'}
            </div>
          ) : (
            <>
              {value && (
                <button
                  onClick={handleClear}
                  className="w-full px-3 py-2 text-left text-sm text-red-600 hover:bg-red-50 hover:text-red-700"
                >
                  ✕ Effacer la sélection
                </button>
              )}
              {filteredTransporteurs.map((transporteur) => (
                <button
                  key={transporteur.id}
                  onClick={() => handleSelect(transporteur)}
                  className={`w-full px-3 py-2 text-left text-sm hover:bg-blue-50 ${
                    value === transporteur.id ? 'bg-blue-100 text-blue-900' : 'text-gray-900'
                  }`}
                >
                  <div className="font-medium">{transporteur.nom}</div>
                  {transporteur.zone && (
                    <div className="text-xs text-gray-500">{transporteur.zone}</div>
                  )}
                  {transporteur.telephone && (
                    <div className="text-xs text-gray-400">{transporteur.telephone}</div>
                  )}
                </button>
              ))}
            </>
          )}
        </div>
      )}

      {/* Champ caché pour la validation du formulaire */}
      {required && (
        <input
          type="hidden"
          value={value || ''}
          required
        />
      )}

      {/* Modale d'ajout - Component not implemented */}
      {showAddModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-[10000]">
          <div className="bg-white p-6 rounded-lg">
            <h3 className="text-lg font-medium mb-4">Ajouter un transporteur</h3>
            <p className="text-gray-600 mb-4">Fonctionnalité en cours de développement</p>
            <button
              onClick={() => setShowAddModal(false)}
              className="px-4 py-2 bg-gray-500 text-white rounded hover:bg-gray-600"
            >
              Fermer
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default TransporteurSelectWithAdd;
