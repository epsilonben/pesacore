import React, { useState } from 'react';
import SearchableSelect from './SearchableSelect';

const SearchableSelectDemo: React.FC = () => {
  const [selectedValue, setSelectedValue] = useState('');

  const demoOptions = [
    { value: 'option-1', label: 'Option 1 - Description détaillée' },
    { value: 'option-2', label: 'Option 2 - Autre description' },
    { value: 'option-3', label: 'Option 3 - Encore une description' },
    { value: 'option-4', label: 'Option 4 - Description finale' },
    { value: 'option-5', label: 'Option 5 - Dernière description' },
  ];

  return (
    <div className="p-6 max-w-md mx-auto">
      <h2 className="text-lg font-semibold mb-4">Démonstration SearchableSelect</h2>
      
      <div className="space-y-4">
        <SearchableSelect
          value={selectedValue}
          onChange={setSelectedValue}
          options={demoOptions}
          placeholder="Sélectionner une option"
          label="Sélection avec recherche"
        />

        <div className="mt-4 p-3 bg-gray-100 rounded">
          <p className="text-sm text-gray-600">
            <strong>Valeur sélectionnée :</strong> {selectedValue || 'Aucune'}
          </p>
        </div>

        <div className="mt-4 text-xs text-gray-500">
          <p>Fonctionnalités :</p>
          <ul className="list-disc list-inside mt-1 space-y-1">
            <li>Recherche en temps réel</li>
            <li>Navigation au clavier</li>
            <li>Fermeture automatique</li>
            <li>Design responsive</li>
            <li>Accessibilité</li>
          </ul>
        </div>
      </div>
    </div>
  );
};

export default SearchableSelectDemo;
