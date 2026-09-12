import React, { useState } from 'react';
import DashboardPage from '@/pages/DashboardPage';
import DashboardTest from './DashboardTest';

const DashboardIntegrationDemo: React.FC = () => {
  const [activeDemo, setActiveDemo] = useState<'dashboard' | 'test'>('dashboard');

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Démonstration du Tableau de Bord</h1>
          <p className="mt-2 text-gray-600">
            Testez l'intégration complète du tableau de bord avec le backend
          </p>
        </div>

        {/* Navigation des démos */}
        <div className="mb-8">
          <div className="border-b border-gray-200">
            <nav className="-mb-px flex space-x-8">
              <button
                onClick={() => setActiveDemo('dashboard')}
                className={`py-2 px-1 border-b-2 font-medium text-sm ${
                  activeDemo === 'dashboard'
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                <i className="fas fa-tachometer-alt mr-2"></i>
                Tableau de Bord Complet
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
                Test des Données
              </button>
            </nav>
          </div>
        </div>

        {/* Contenu des démos */}
        <div className="bg-white rounded-lg shadow">
          {activeDemo === 'dashboard' && (
            <div>
              <div className="p-6 border-b border-gray-200">
                <h2 className="text-xl font-semibold text-gray-900 mb-2">
                  Tableau de Bord Intégré
                </h2>
                <p className="text-gray-600">
                  Cette interface utilise le composant DashboardPage avec intégration backend complète.
                  Toutes les données sont récupérées en temps réel depuis l'API des statistiques.
                </p>
              </div>
              <DashboardPage />
            </div>
          )}
          
          {activeDemo === 'test' && (
            <div>
              <div className="p-6 border-b border-gray-200">
                <h2 className="text-xl font-semibold text-gray-900 mb-2">
                  Test des Données du Tableau de Bord
                </h2>
                <p className="text-gray-600">
                  Ce composant teste tous les endpoints utilisés par le tableau de bord et affiche les données brutes.
                  Utilisez-le pour déboguer et vérifier le bon fonctionnement des APIs.
                </p>
              </div>
              <DashboardTest />
            </div>
          )}
        </div>

        {/* Informations sur l'intégration */}
        <div className="mt-8 bg-green-50 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-green-900 mb-4">
            <i className="fas fa-check-circle mr-2"></i>
            Fonctionnalités Intégrées
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-sm">
            <div>
              <h4 className="font-medium text-green-800 mb-2">Statistiques en Temps Réel</h4>
              <ul className="space-y-1 text-green-700">
                <li>• Pesées d'aujourd'hui</li>
                <li>• Refoulements et taux de refoulement</li>
                <li>• Taux de conformité</li>
                <li>• Stock total et poids net</li>
              </ul>
            </div>
            <div>
              <h4 className="font-medium text-green-800 mb-2">Graphiques Dynamiques</h4>
              <ul className="space-y-1 text-green-700">
                <li>• Graphique linéaire des pesées par jour</li>
                <li>• Graphique en secteurs du statut des pesées</li>
                <li>• Périodes configurables (7, 30, 90 jours)</li>
                <li>• Données mises à jour automatiquement</li>
              </ul>
            </div>
          </div>
        </div>

        {/* Endpoints utilisés */}
        <div className="mt-8 bg-blue-50 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-blue-900 mb-4">
            <i className="fas fa-code mr-2"></i>
            Endpoints Utilisés
          </h3>
          <div className="text-sm text-blue-700">
            <p className="mb-2">Le tableau de bord utilise les endpoints suivants :</p>
            <ul className="space-y-1 ml-4">
              <li>• <code>GET /api/v1/weighing/api/statistics/general_stats/</code> - Statistiques générales</li>
              <li>• <code>GET /api/v1/weighing/api/statistics/time_series/?period=day</code> - Données temporelles</li>
            </ul>
            <p className="mt-3">
              <strong>Paramètres de filtrage :</strong>
            </p>
            <ul className="space-y-1 ml-4">
              <li>• <code>start_date</code> : Date de début (format YYYY-MM-DD)</li>
              <li>• <code>end_date</code> : Date de fin (format YYYY-MM-DD)</li>
              <li>• <code>period</code> : Période pour les données temporelles (day)</li>
            </ul>
          </div>
        </div>

        {/* Améliorations possibles */}
        <div className="mt-8 bg-yellow-50 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-yellow-900 mb-4">
            <i className="fas fa-lightbulb mr-2"></i>
            Améliorations Possibles
          </h3>
          <div className="text-sm text-yellow-700">
            <ul className="space-y-1">
              <li>• Ajouter des alertes en temps réel</li>
              <li>• Intégrer des données de qualité des produits</li>
              <li>• Ajouter des comparaisons avec les périodes précédentes</li>
              <li>• Implémenter des notifications push</li>
              <li>• Ajouter des filtres par produit, client, etc.</li>
              <li>• Intégrer des données météo ou externes</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DashboardIntegrationDemo;
