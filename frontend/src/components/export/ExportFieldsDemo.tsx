import React, { useState } from 'react';
import { HistoryPesee } from '@/services/historyService';
import FieldSelector, { ExportField } from './FieldSelector';
import { getAvailableExportFields, getDefaultFieldsForExport } from '@/services/exportFieldsConfig';
import ExportModal from './ExportModal';

const ExportFieldsDemo: React.FC = () => {
  const [availableFields, setAvailableFields] = useState<ExportField[]>([]);
  const [selectedFields, setSelectedFields] = useState<string[]>([]);
  const [showExportModal, setShowExportModal] = useState(false);
  const [exportType, setExportType] = useState<'pdf' | 'excel' | 'csv'>('pdf');

  // Données de démonstration
  const demoWeighings: HistoryPesee[] = [
    {
      id: '1',
      reference: 'REF-001',
      date_heure: '2024-01-15T10:30:00Z',
      statut: 'COMPLETEE',
      statut_display: 'Complétée',
      type_pesee: 'ENTREE',
      type_pesee_display: 'Entrée',
      provenance: 'INTERNE',
      destination: 'Stock',
      numero_lot: 'LOT-001',
      poids_brut: 25000,
      poids_tare: 8000,
      poids_net: 17000,
      poids_theorique: 17000,
      observations: 'Pesée normale',
      en_stock: true,
      camion_immatriculation: 'AB-123-CD',
      chauffeur_nom: 'Dupont Jean',
      produit_nom: 'Maïs',
      fournisseur_nom: 'Ferme Moderne',
      client_nom: 'Coopérative Agricole',
      exportateur_nom: 'Export Côte d\'Ivoire',
      created_at: '2024-01-15T10:00:00Z',
      updated_at: '2024-01-15T10:30:00Z',
      produit_info: {
        id: 1,
        nom: 'Maïs',
        code: 'MAIS001',
        type: 'Céréale',
        type_display: 'Céréale',
        unite: 'kg',
        categorie: 'Céréales'
      },
      camion_info: {
        id: 1,
        immatriculation: 'AB-123-CD',
        marque: 'Mercedes',
        modele: 'Actros',
        capacite: 25000,
        proprietaire: 'Transport ABC'
      },
      remorque_info: {
        id: 1,
        immatriculation: 'XY-456-ZW',
        marque: 'Schmitz',
        modele: 'S.CS'
      },
      chauffeur_info: {
        id: 1,
        nom: 'Dupont',
        prenom: 'Jean',
        telephone: '+225 07 12 34 56 78',
        email: 'jean.dupont@email.com'
      },
      convoyeur_info: {
        id: 1,
        nom: 'Martin',
        prenom: 'Pierre',
        telephone: '+225 07 98 76 54 32',
        email: 'pierre.martin@email.com'
      },
      client_info: {
        id: 1,
        nom: 'Coopérative Agricole',
        code: 'COOP001',
        type: 'Client',
        telephone: '+225 20 30 40 50',
        email: 'coop@example.com',
        secteur: 'Agriculture',
        adresse: 'Abidjan, Côte d\'Ivoire'
      },
      fournisseur_info: {
        id: 1,
        nom: 'Ferme Moderne',
        code: 'FARM001',
        cooperative: 'Coop Ferme',
        contact: 'Contact Ferme',
        email: 'ferme@example.com',
        adresse: 'Bouaké, Côte d\'Ivoire'
      },
      transporteur_info: {
        id: 1,
        nom: 'Transport Express',
        code: 'TRANS001'
      },
      exportateur_info: {
        id: 1,
        nom: 'Export Côte d\'Ivoire',
        code: 'EXPORT001',
        type: 'Export',
        telephone: '+225 20 30 40 50',
        email: 'export@example.com',
        pays: 'Côte d\'Ivoire',
        zone: 'Abidjan'
      },
      created_by: {
        id: 1,
        username: 'admin',
        nom: 'Administrateur'
      },
      updated_by: {
        id: 1,
        username: 'admin',
        nom: 'Administrateur'
      }
    },
    {
      id: '2',
      reference: 'REF-002',
      date_heure: '2024-01-15T14:45:00Z',
      statut: 'EN_COURS',
      statut_display: 'En cours',
      type_pesee: 'SORTIE',
      type_pesee_display: 'Sortie',
      provenance: 'EXTERNE',
      destination: 'Export',
      numero_lot: 'LOT-002',
      poids_brut: 18000,
      poids_tare: 7500,
      poids_net: 10500,
      observations: 'En cours de traitement',
      en_stock: false,
      camion_immatriculation: 'EF-789-GH',
      chauffeur_nom: 'Bernard Marie',
      produit_nom: 'Riz',
      fournisseur_nom: 'Ferme Moderne',
      client_nom: 'Coopérative Agricole',
      exportateur_nom: 'Export Côte d\'Ivoire',
      created_at: '2024-01-15T14:30:00Z',
      updated_at: '2024-01-15T14:45:00Z',
      produit_info: {
        id: 2,
        nom: 'Riz',
        code: 'RIZ001',
        type: 'Céréale',
        type_display: 'Céréale',
        unite: 'kg',
        categorie: 'Céréales'
      },
      camion_info: {
        id: 2,
        immatriculation: 'EF-789-GH',
        marque: 'Volvo',
        modele: 'FH',
        capacite: 20000,
        proprietaire: 'Transport XYZ'
      },
      remorque_info: {
        id: 2,
        immatriculation: 'UV-123-WX',
        marque: 'Krone',
        modele: 'ProfiLiner'
      },
      chauffeur_info: {
        id: 2,
        nom: 'Bernard',
        prenom: 'Marie',
        telephone: '+225 07 11 22 33 44',
        email: 'marie.bernard@email.com'
      },
      convoyeur_info: {
        id: 2,
        nom: 'Leroy',
        prenom: 'Sophie',
        telephone: '+225 07 99 88 77 66',
        email: 'sophie.leroy@email.com'
      },
      client_info: {
        id: 2,
        nom: 'Distributeur Central',
        code: 'DIST001',
        type: 'Client',
        telephone: '+225 30 64 12 34',
        email: 'distributeur@example.com',
        secteur: 'Commerce',
        adresse: 'Yamoussoukro, Côte d\'Ivoire'
      },
      fournisseur_info: {
        id: 2,
        nom: 'Ferme Moderne 2',
        code: 'FARM002',
        cooperative: 'Coop Ferme 2',
        contact: 'Contact Ferme 2',
        email: 'ferme2@example.com',
        adresse: 'Bouaké, Côte d\'Ivoire'
      },
      transporteur_info: {
        id: 2,
        nom: 'Transport Express 2',
        code: 'TRANS002'
      },
      exportateur_info: {
        id: 2,
        nom: 'Export Côte d\'Ivoire 2',
        code: 'EXPORT002',
        type: 'Export',
        telephone: '+225 30 40 50 60',
        email: 'export2@example.com',
        pays: 'Côte d\'Ivoire',
        zone: 'Yamoussoukro'
      },
      created_by: {
        id: 2,
        username: 'operator',
        nom: 'Opérateur'
      }
    }
  ];

  React.useEffect(() => {
    const fields = getAvailableExportFields();
    setAvailableFields(fields);
    
    // Sélectionner les champs par défaut
    const defaultFields = getDefaultFieldsForExport('pdf');
    setSelectedFields(defaultFields);
  }, []);

  const handleExportClick = (type: 'pdf' | 'excel' | 'csv') => {
    setExportType(type);
    setShowExportModal(true);
  };

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <h2 className="text-2xl font-bold mb-6">Démonstration - Sélection de Champs d'Export</h2>
      
      <div className="space-y-6">
        {/* Informations sur les données de démonstration */}
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <h3 className="font-semibold text-blue-900 mb-2">Données de démonstration</h3>
          <p className="text-blue-800 text-sm">
            {demoWeighings.length} pesée{demoWeighings.length > 1 ? 's' : ''} de test avec des données complètes 
            incluant tous les champs disponibles pour l'export.
          </p>
        </div>

        {/* Sélecteur de champs */}
        <FieldSelector
          weighings={demoWeighings}
          selectedFields={selectedFields}
          onFieldsChange={setSelectedFields}
          availableFields={availableFields}
        />

        {/* Boutons d'export */}
        <div className="flex space-x-4">
          <button
            onClick={() => handleExportClick('pdf')}
            className="px-6 py-3 bg-red-600 hover:bg-red-700 text-white rounded-lg transition-colors flex items-center"
          >
            <i className="fas fa-file-pdf mr-2"></i>
            Exporter en PDF
          </button>
          <button
            onClick={() => handleExportClick('excel')}
            className="px-6 py-3 bg-green-600 hover:bg-green-700 text-white rounded-lg transition-colors flex items-center"
          >
            <i className="fas fa-file-excel mr-2"></i>
            Exporter en Excel
          </button>
          <button
            onClick={() => handleExportClick('csv')}
            className="px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors flex items-center"
          >
            <i className="fas fa-file-csv mr-2"></i>
            Exporter en CSV
          </button>
        </div>

        {/* Statistiques */}
        <div className="bg-gray-50 rounded-lg p-4">
          <h3 className="font-semibold text-gray-900 mb-2">Statistiques</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
            <div>
              <span className="text-gray-600">Champs disponibles:</span>
              <span className="ml-2 font-medium">{availableFields.length}</span>
            </div>
            <div>
              <span className="text-gray-600">Champs sélectionnés:</span>
              <span className="ml-2 font-medium">{selectedFields.length}</span>
            </div>
            <div>
              <span className="text-gray-600">Pesées:</span>
              <span className="ml-2 font-medium">{demoWeighings.length}</span>
            </div>
            <div>
              <span className="text-gray-600">Catégories:</span>
              <span className="ml-2 font-medium">
                {new Set(availableFields.map(f => f.category)).size}
              </span>
            </div>
          </div>
        </div>

        {/* Aperçu des champs sélectionnés */}
        <div className="bg-gray-50 rounded-lg p-4">
          <h3 className="font-semibold text-gray-900 mb-2">Aperçu des champs sélectionnés</h3>
          <div className="flex flex-wrap gap-2">
            {selectedFields.map(fieldKey => {
              const field = availableFields.find(f => f.key === fieldKey);
              return field ? (
                <span
                  key={fieldKey}
                  className={`px-2 py-1 rounded-full text-xs ${
                    field.required 
                      ? 'bg-blue-100 text-blue-800' 
                      : 'bg-green-100 text-green-800'
                  }`}
                >
                  {field.label}
                  {field.required && ' *'}
                </span>
              ) : null;
            })}
          </div>
        </div>
      </div>

      {/* Modal d'export */}
      <ExportModal
        isOpen={showExportModal}
        onClose={() => setShowExportModal(false)}
        weighings={demoWeighings}
        exportType={exportType}
      />
    </div>
  );
};

export default ExportFieldsDemo;
