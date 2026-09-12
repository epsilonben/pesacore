import React, { useState } from 'react';
import exportService from '@/services/exportService';
import { HistoryPesee } from '@/services/historyService';

const ExportTest: React.FC = () => {
  const [exporting, setExporting] = useState(false);
  const [exportType, setExportType] = useState<'pdf' | 'excel' | 'csv'>('pdf');

  // Données de test
  const testData: HistoryPesee[] = [
    {
      id: '1',
      reference: 'PES-001',
      date_heure: '2024-01-15T10:30:00Z',
      statut: 'COMPLETEE',
      statut_display: 'Complétée',
      type_pesee: 'ENTREE',
      type_pesee_display: 'Entrée',
      provenance: 'INTERNE',
      destination: 'Stock',
      numero_lot: 'LOT-001',
      poids_brut: 1500,
      poids_tare: 200,
      poids_net: 1300,
      observations: 'Test d\'export',
      en_stock: true,
      camion_immatriculation: 'AB-123-CD',
      chauffeur_nom: 'Dupont Jean',
      produit_nom: 'cacao',
      fournisseur_nom: 'Fournisseur Test',
      client_nom: 'Client Test',
      exportateur_nom: 'Exportateur Test',
      created_at: '2024-01-15T10:30:00Z',
      updated_at: '2024-01-15T10:30:00Z',
      camion: { id: 1, immatriculation: 'AB-123-CD', marque: 'Test', modele: 'Test', proprietaire: 'Test' },
      chauffeur: { id: 1, nom: 'Dupont', prenom: 'Jean', telephone: '0123456789', email: 'jean.dupont@test.com' },
      client: { id: 1, nom: 'Client Test', code: 'CLI001', type: 'Client', telephone: '0123456789', email: 'client@test.com', secteur: 'Agriculture', adresse: 'Abidjan' },
      fournisseur: { id: 1, nom: 'Fournisseur Test', code: 'FOUR001', cooperative: 'Coop Test', contact: 'Contact Test', email: 'fournisseur@test.com', adresse: 'Abidjan' },
      transporteur: { id: 1, nom: 'Transporteur Test', code: 'TRP001' },
      exportateur: { id: 1, nom: 'Exportateur Test', code: 'EXP001', type: 'Export', telephone: '0987654321', email: 'export@test.com', pays: 'Côte d\'Ivoire', zone: 'Abidjan' }
    },
    {
      id: '2',
      reference: 'PES-002',
      date_heure: '2024-01-16T14:45:00Z',
      statut: 'REFOULEE',
      statut_display: 'Refoulée',
      type_pesee: 'SORTIE',
      type_pesee_display: 'Sortie',
      provenance: 'EXTERNE',
      destination: 'Export',
      numero_lot: 'LOT-002',
      poids_brut: 1200,
      poids_tare: 180,
      poids_net: 1020,
      observations: 'Test d\'export 2',
      en_stock: false,
      camion_immatriculation: 'EF-456-GH',
      chauffeur_nom: 'Martin Marie',
      produit_nom: 'cafe',
      fournisseur_nom: 'Fournisseur Test 2',
      client_nom: 'Client Test 2',
      exportateur_nom: 'Exportateur Test 2',
      created_at: '2024-01-16T14:45:00Z',
      updated_at: '2024-01-16T14:45:00Z',
      camion: { id: 2, immatriculation: 'EF-456-GH', marque: 'Test', modele: 'Test', proprietaire: 'Test' },
      chauffeur: { id: 2, nom: 'Martin', prenom: 'Marie', telephone: '0987654321', email: 'marie.martin@test.com' },
      client: { id: 2, nom: 'Client Test 2', code: 'CLI002', type: 'Client', telephone: '0987654321', email: 'client2@test.com', secteur: 'Agriculture', adresse: 'Abidjan' },
      fournisseur: { id: 2, nom: 'Fournisseur Test 2', code: 'FOUR002', cooperative: 'Coop Test 2', contact: 'Contact Test 2', email: 'fournisseur2@test.com', adresse: 'Abidjan' },
      transporteur: { id: 2, nom: 'Transporteur Test 2', code: 'TRP002' },
      exportateur: { id: 2, nom: 'Exportateur Test 2', code: 'EXP002', type: 'Export', telephone: '0987654321', email: 'export2@test.com', pays: 'Côte d\'Ivoire', zone: 'Abidjan' }
    }
  ];

  const handleExport = async () => {
    try {
      setExporting(true);
      const filename = exportService.generateFilename('test_pesees', exportType);
      
      const exportOptions = {
        filename,
        fields: [],
        selectedFieldKeys: []
      };

      switch (exportType) {
        case 'pdf':
          await exportService.exportToPDF(testData, exportOptions);
          break;
        case 'excel':
          await exportService.exportToExcel(testData, exportOptions);
          break;
        case 'csv':
          await exportService.exportToCSV(testData, exportOptions);
          break;
      }
    } catch (error) {
      console.error('Erreur lors de l\'export:', error);
      alert('Erreur lors de l\'export');
    } finally {
      setExporting(false);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <h2 className="text-xl font-bold mb-4">Test des Exports</h2>
      
      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Type d'export
          </label>
          <select
            value={exportType}
            onChange={(e) => setExportType(e.target.value as 'pdf' | 'excel' | 'csv')}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          >
            <option value="pdf">PDF</option>
            <option value="excel">Excel (XLSX)</option>
            <option value="csv">CSV</option>
          </select>
        </div>

        <div className="bg-gray-50 p-4 rounded-lg">
          <h3 className="font-medium text-gray-900 mb-2">Données de test</h3>
          <p className="text-sm text-gray-600">
            {testData.length} pesée{testData.length > 1 ? 's' : ''} de test
          </p>
          <div className="mt-2 text-xs text-gray-500">
            <div>• PES-001 - Cacao - 1500kg (Complétée)</div>
            <div>• PES-002 - Café - 1200kg (Refoulée)</div>
          </div>
        </div>

        <button
          onClick={handleExport}
          disabled={exporting}
          className="w-full px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white rounded-lg transition-colors flex items-center justify-center"
        >
          {exporting ? (
            <>
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
              Export en cours...
            </>
          ) : (
            <>
              <i className="fas fa-download mr-2"></i>
              Exporter en {exportType.toUpperCase()}
            </>
          )}
        </button>

        <div className="text-xs text-gray-500">
          <p>Le fichier sera téléchargé automatiquement dans votre dossier de téléchargements.</p>
        </div>
      </div>
    </div>
  );
};

export default ExportTest;
