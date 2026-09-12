import React from 'react';
import VilleFormExample from '@/components/VilleFormExample';

const VillesTestPage: React.FC = () => {
  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-900">
            Test des Villes de Côte d'Ivoire
          </h1>
          <p className="mt-2 text-lg text-gray-600">
            Démonstration des composants et services pour la gestion des villes
          </p>
        </div>
        
        <VilleFormExample />
      </div>
    </div>
  );
};

export default VillesTestPage;
