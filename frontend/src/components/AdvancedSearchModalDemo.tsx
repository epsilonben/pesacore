import React, { useState } from 'react';
import AdvancedSearchModal from './AdvancedSearchModal';
import OptionsServiceTest from './OptionsServiceTest';
import AdvancedSearchModalTest from './AdvancedSearchModalTest';
import ExportTest from './ExportTest';
import PDFExportTest from './PDFExportTest';
import PDFModuleTest from './PDFModuleTest';
import PDFServiceTest from './PDFServiceTest';
import StatisticsDemo from './StatisticsDemo';
import ExportFieldsDemo from './export/ExportFieldsDemo';
import { HistoryFilters } from '@/services/historyService';

const AdvancedSearchModalDemo: React.FC = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [filters, setFilters] = useState<HistoryFilters>({
    search: '',
    produit: '',
    statut: '',
    type_pesee: '',
    date_from: '',
    date_to: '',
    vehicule: '',
    remorque: '',
    chauffeur: '',
    convoyeur: '',
    client: '',
    fournisseur: '',
    transporteur: '',
    exportateur: '',
    page: 1,
    page_size: 20
  });

  const handleApplyFilters = (newFilters: HistoryFilters) => {
    setFilters(newFilters);
    console.log('Filtres appliqués:', newFilters);
  };

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-2xl font-bold mb-6">Démonstration - Modal de Recherche Avancée Amélioré</h1>
        
        <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
          <h2 className="text-lg font-semibold mb-4">Filtres actuels</h2>
          <pre className="bg-gray-100 p-4 rounded text-sm overflow-auto max-h-64">
            {JSON.stringify(filters, null, 2)}
          </pre>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
          <div className="bg-white rounded-lg shadow-lg p-6">
            <h3 className="text-lg font-semibold mb-4">Fonctionnalités</h3>
            <ul className="space-y-2 text-sm text-gray-600">
              <li>✅ Mots clés en premier champ</li>
              <li>✅ Dates par défaut (30 derniers jours)</li>
              <li>✅ Périodes prédéfinies en option</li>
              <li>✅ SearchableSelect pour Transport</li>
              <li>✅ SearchableSelect pour Acteurs</li>
              <li>✅ Chargement depuis le backend</li>
              <li>✅ Interface moderne et responsive</li>
            </ul>
          </div>

          <div className="bg-white rounded-lg shadow-lg p-6">
            <h3 className="text-lg font-semibold mb-4">Actions</h3>
            <div className="space-y-3">
              <button
                onClick={() => setIsOpen(true)}
                className="w-full px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
              >
                <i className="fas fa-search-plus mr-2"></i>
                Ouvrir la recherche avancée
              </button>
              
              <button
                onClick={() => setFilters({
                  search: '',
                  produit: '',
                  statut: '',
                  type_pesee: '',
                  date_from: '',
                  date_to: '',
                  vehicule: '',
                  remorque: '',
                  chauffeur: '',
                  convoyeur: '',
                  client: '',
                  fournisseur: '',
                  transporteur: '',
                  exportateur: '',
                  page: 1,
                  page_size: 20
                })}
                className="w-full px-6 py-3 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition-colors"
              >
                <i className="fas fa-undo mr-2"></i>
                Réinitialiser les filtres
              </button>
            </div>
          </div>
        </div>

        {/* Test du service d'options */}
        <OptionsServiceTest />
        
        {/* Test complet avec backend */}
        <div className="mt-8">
          <AdvancedSearchModalTest />
        </div>

        {/* Test des exports */}
        <div className="mt-8">
          <ExportTest />
        </div>

        {/* Test spécifique PDF */}
        <div className="mt-8">
          <PDFExportTest />
        </div>

        {/* Test des modules PDF */}
        <div className="mt-8">
          <PDFModuleTest />
        </div>

        {/* Test du service PDF */}
        <div className="mt-8">
          <PDFServiceTest />
        </div>


        {/* Démonstration de la page de statistiques */}
        <div className="mt-8">
          <StatisticsDemo />
        </div>

        {/* Démonstration du système de sélection de champs */}
        <div className="mt-8">
          <ExportFieldsDemo />
        </div>
      </div>

      <AdvancedSearchModal
        isOpen={isOpen}
        onClose={() => setIsOpen(false)}
        onApplyFilters={handleApplyFilters}
        currentFilters={filters}
      />
    </div>
  );
};

export default AdvancedSearchModalDemo;