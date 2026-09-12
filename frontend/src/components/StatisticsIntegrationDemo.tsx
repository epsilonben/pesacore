import React, { useState } from 'react';
import StatisticsTab from './statistics/StatisticsTab';
import StatisticsDemo from './StatisticsDemo';

const StatisticsIntegrationDemo: React.FC = () => {
  const [activeDemo, setActiveDemo] = useState<'integration' | 'test'>('integration');

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Démonstration des Statistiques</h1>
          <p className="mt-2 text-gray-600">
            Testez l'intégration complète des statistiques avec le backend
          </p>
        </div>

        {/* Navigation des démos */}
        <div className="mb-8">
          <div className="border-b border-gray-200">
            <nav className="-mb-px flex space-x-8">
              <button
                onClick={() => setActiveDemo('integration')}
                className={`py-2 px-1 border-b-2 font-medium text-sm ${
                  activeDemo === 'integration'
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                <i className="fas fa-chart-bar mr-2"></i>
                Interface Complète
              </button>
              <button
                onClick={() => setActiveDemo('test')}
                className={`py-2 px-1 border-b-2 font-medium text-sm ${
                  activeDemo === 'test'
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                <i className="fas fa-bug mr-2"></i>
                Test des APIs
              </button>
            </nav>
          </div>
        </div>

        {/* Contenu des démos */}
        <div className="bg-white rounded-lg shadow">
          {activeDemo === 'integration' && (
            <div className="p-6">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">
                Interface Complète des Statistiques
              </h2>
              <p className="text-gray-600 mb-6">
                Cette interface utilise le composant StatisticsTab avec intégration backend complète.
                Les données sont récupérées en temps réel depuis l'API.
              </p>
              <StatisticsTab />
            </div>
          )}
          
          {activeDemo === 'test' && (
            <div className="p-6">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">
                Test des APIs de Statistiques
              </h2>
              <p className="text-gray-600 mb-6">
                Ce composant teste tous les endpoints des statistiques et affiche les données brutes.
                Utilisez-le pour déboguer et vérifier le bon fonctionnement des APIs.
              </p>
              <StatisticsDemo />
            </div>
          )}
        </div>

        {/* Informations sur les endpoints */}
        <div className="mt-8 bg-blue-50 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-blue-900 mb-4">
            <i className="fas fa-info-circle mr-2"></i>
            Endpoints Disponibles
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
            <div>
              <h4 className="font-medium text-blue-800 mb-2">Statistiques Générales</h4>
              <ul className="space-y-1 text-blue-700">
                <li>• <code>GET /api/v1/weighing/api/statistics/general_stats/</code></li>
                <li>• <code>GET /api/v1/weighing/api/statistics/time_series/</code></li>
                <li>• <code>GET /api/v1/weighing/api/statistics/product_stats/</code></li>
                <li>• <code>GET /api/v1/weighing/api/statistics/client_stats/</code></li>
              </ul>
            </div>
            <div>
              <h4 className="font-medium text-blue-800 mb-2">Statistiques Détaillées</h4>
              <ul className="space-y-1 text-blue-700">
                <li>• <code>GET /api/v1/weighing/api/statistics/driver_stats/</code></li>
                <li>• <code>GET /api/v1/weighing/api/statistics/vehicle_stats/</code></li>
                <li>• <code>GET /api/v1/weighing/api/statistics/supplier_stats/</code></li>
                <li>• <code>GET /api/v1/weighing/api/statistics/transporter_stats/</code></li>
                <li>• <code>GET /api/v1/weighing/api/statistics/exporter_stats/</code></li>
              </ul>
            </div>
          </div>
          <div className="mt-4">
            <h4 className="font-medium text-blue-800 mb-2">Rapports</h4>
            <ul className="space-y-1 text-blue-700">
              <li>• <code>POST /api/v1/weighing/api/statistics/custom_report/</code></li>
              <li>• <code>GET /api/v1/weighing/api/statistics/predefined_reports/</code></li>
            </ul>
          </div>
        </div>

        {/* Paramètres de filtrage */}
        <div className="mt-8 bg-green-50 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-green-900 mb-4">
            <i className="fas fa-filter mr-2"></i>
            Paramètres de Filtrage
          </h3>
          <div className="text-sm text-green-700">
            <p className="mb-2">Tous les endpoints supportent les paramètres de filtrage suivants :</p>
            <ul className="space-y-1 ml-4">
              <li>• <code>start_date</code> : Date de début (format YYYY-MM-DD)</li>
              <li>• <code>end_date</code> : Date de fin (format YYYY-MM-DD)</li>
              <li>• <code>period</code> : Période pour les données temporelles (day, week, month, year)</li>
            </ul>
            <p className="mt-3">
              <strong>Exemple :</strong> <code>GET /api/v1/weighing/api/statistics/general_stats/?start_date=2024-01-01&end_date=2024-12-31</code>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default StatisticsIntegrationDemo;
