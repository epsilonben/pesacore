import React, { useState } from 'react';
import StatisticsPage from '@/pages/StatisticsPage';

const StatisticsDemo: React.FC = () => {
  const [showDemo, setShowDemo] = useState(false);

  if (!showDemo) {
    return (
      <div className="bg-white rounded-lg shadow-lg p-6">
        <h2 className="text-xl font-bold mb-4">Démonstration - Page de Statistiques</h2>
        
        <div className="space-y-4">
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <h3 className="font-semibold text-blue-900 mb-2">Nouvelle Page de Statistiques</h3>
            <p className="text-blue-800 text-sm">
              Une page complète avec deux onglets : Statistiques et État de Gestion.
              Inclut des graphiques interactifs avec Recharts et un créateur de rapports personnalisés.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="bg-green-50 border border-green-200 rounded-lg p-4">
              <h4 className="font-medium text-green-900 mb-2">Onglet Statistiques</h4>
              <ul className="text-green-800 text-sm space-y-1">
                <li>• Indicateurs clés avec icônes</li>
                <li>• Graphiques par période (jour/semaine/mois/année)</li>
                <li>• Graphiques linéaires, en barres, en aires et en secteurs</li>
                <li>• Données simulées avec Recharts</li>
              </ul>
            </div>

            <div className="bg-purple-50 border border-purple-200 rounded-lg p-4">
              <h4 className="font-medium text-purple-900 mb-2">Onglet État de Gestion</h4>
              <ul className="text-purple-800 text-sm space-y-1">
                <li>• Rapports prédéfinis par catégorie</li>
                <li>• Export PDF/Excel/CSV</li>
                <li>• Créateur de rapports personnalisés</li>
                <li>• Sélection de champs par catégorie</li>
                <li>• Graphiques configurables</li>
              </ul>
            </div>
          </div>

          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
            <h4 className="font-medium text-yellow-900 mb-2">Fonctionnalités Techniques</h4>
            <ul className="text-yellow-800 text-sm space-y-1">
              <li>• Package Recharts pour les graphiques</li>
              <li>• Package date-fns pour la gestion des dates</li>
              <li>• Service de statistiques avec filtres avancés</li>
              <li>• Interface responsive et moderne</li>
              <li>• Gestion d'états avec React hooks</li>
            </ul>
          </div>

          <button
            onClick={() => setShowDemo(true)}
            className="w-full px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors flex items-center justify-center"
          >
            <i className="fas fa-chart-bar mr-2"></i>
            Ouvrir la Démonstration
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="fixed inset-0 bg-white z-50 overflow-auto">
      <div className="sticky top-0 bg-white border-b border-gray-200 p-4 z-10">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-bold text-gray-900">Démonstration - Page de Statistiques</h2>
          <button
            onClick={() => setShowDemo(false)}
            className="px-4 py-2 bg-gray-600 hover:bg-gray-700 text-white rounded-lg transition-colors"
          >
            <i className="fas fa-times mr-2"></i>
            Fermer
          </button>
        </div>
      </div>
      <StatisticsPage />
    </div>
  );
};

export default StatisticsDemo;
