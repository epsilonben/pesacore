import React, { useState } from 'react';
import TransporteurSelect from '../TransporteurSelect';
import TransporteurSelectWithAdd from '../TransporteurSelectWithAdd';

const TransporteurDemo: React.FC = () => {
  const [selectedTransporteur1, setSelectedTransporteur1] = useState<number | null>(null);
  const [selectedTransporteur2, setSelectedTransporteur2] = useState<number | null>(null);

  return (
    <div className="max-w-4xl mx-auto p-6 space-y-8">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">
        🚚 Démonstration des Composants Transporteur
      </h1>

      {/* Sélecteur simple */}
      <div className="bg-white p-6 rounded-lg shadow-md">
        <h2 className="text-xl font-semibold text-gray-800 mb-4">
          Sélecteur Simple
        </h2>
        <p className="text-gray-600 mb-4">
          Composant de sélection de transporteur avec recherche intégrée.
        </p>
        
        <div className="max-w-md">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Transporteur *
          </label>
          <TransporteurSelect
            value={selectedTransporteur1}
            onChange={setSelectedTransporteur1}
            placeholder="Choisir un transporteur"
            required
          />
        </div>

        {selectedTransporteur1 && (
          <div className="mt-4 p-3 bg-blue-50 rounded-md">
            <p className="text-sm text-blue-800">
              <strong>Transporteur sélectionné:</strong> ID {selectedTransporteur1}
            </p>
          </div>
        )}
      </div>

      {/* Sélecteur avec ajout */}
      <div className="bg-white p-6 rounded-lg shadow-md">
        <h2 className="text-xl font-semibold text-gray-800 mb-4">
          Sélecteur avec Ajout
        </h2>
        <p className="text-gray-600 mb-4">
          Composant de sélection avec possibilité d'ajouter un nouveau transporteur directement.
        </p>
        
        <div className="max-w-md">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Transporteur (avec ajout) *
          </label>
          <TransporteurSelectWithAdd
            value={selectedTransporteur2}
            onChange={setSelectedTransporteur2}
            placeholder="Choisir ou ajouter un transporteur"
            required
          />
        </div>

        {selectedTransporteur2 && (
          <div className="mt-4 p-3 bg-green-50 rounded-md">
            <p className="text-sm text-green-800">
              <strong>Transporteur sélectionné:</strong> ID {selectedTransporteur2}
            </p>
          </div>
        )}
      </div>

      {/* Informations */}
      <div className="bg-gray-50 p-6 rounded-lg">
        <h3 className="text-lg font-semibold text-gray-800 mb-3">
          ℹ️ Informations
        </h3>
        <ul className="text-sm text-gray-600 space-y-2">
          <li>• <strong>TransporteurSelect:</strong> Sélection simple avec recherche</li>
          <li>• <strong>TransporteurSelectWithAdd:</strong> Sélection + bouton d'ajout intégré</li>
          <li>• <strong>Recherche:</strong> Par nom ou zone de couverture</li>
          <li>• <strong>Validation:</strong> Support des champs requis</li>
          <li>• <strong>Accessibilité:</strong> Navigation clavier et lecteurs d'écran</li>
        </ul>
      </div>

      {/* État actuel */}
      <div className="bg-white p-6 rounded-lg shadow-md">
        <h3 className="text-lg font-semibold text-gray-800 mb-3">
          📊 État Actuel
        </h3>
        <div className="grid grid-cols-2 gap-4 text-sm">
          <div>
            <strong>Sélecteur 1:</strong>
            <span className={`ml-2 px-2 py-1 rounded text-xs ${
              selectedTransporteur1 ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-600'
            }`}>
              {selectedTransporteur1 ? `ID: ${selectedTransporteur1}` : 'Aucune sélection'}
            </span>
          </div>
          <div>
            <strong>Sélecteur 2:</strong>
            <span className={`ml-2 px-2 py-1 rounded text-xs ${
              selectedTransporteur2 ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-600'
            }`}>
              {selectedTransporteur2 ? `ID: ${selectedTransporteur2}` : 'Aucune sélection'}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TransporteurDemo;
