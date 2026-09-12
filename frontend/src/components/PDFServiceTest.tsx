import React, { useState } from 'react';
import exportService from '@/services/exportService';
import { getAvailableExportFields, getDefaultFieldsForExport } from '@/services/exportFieldsConfig';

const PDFServiceTest: React.FC = () => {
  const [error, setError] = useState<string>('');
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);

  const testPDFService = async () => {
    setLoading(true);
    setError('');
    setSuccess(false);

    try {
      
      // Données de test
      const testWeighings = [
        {
          id: 1,
          reference: 'REF-001',
          date_heure: '2024-01-15T10:30:00Z',
          statut: 'COMPLETEE',
          type_pesee: 'ENTREE',
          poids_brut: 25000,
          poids_tare: 8000,
          poids_net: 17000,
          produit_info: {
            id: 1,
            nom: 'Maïs',
            code: 'MAIS001',
            categorie: 'Céréales'
          },
          camion_info: {
            id: 1,
            immatriculation: 'AB-123-CD',
            marque: 'Mercedes',
            modele: 'Actros'
          },
          chauffeur_info: {
            id: 1,
            nom: 'Dupont',
            prenom: 'Jean',
            telephone: '+225 07 12 34 56 78'
          }
        }
      ];

      // Configuration d'export
      const availableFields = getAvailableExportFields();
      const selectedFields = getDefaultFieldsForExport('pdf');
      
      const options = {
        fields: availableFields,
        selectedFieldKeys: selectedFields,
        filename: 'test-pdf-service.pdf',
        title: 'Test du Service PDF'
      };

     

      // Exécuter l'export
      await exportService.exportToPDF(testWeighings as any, options);
      
      console.log('Export PDF réussi !');
      setSuccess(true);
      
    } catch (err: any) {
      console.error('Erreur lors du test:', err);
      setError(`Erreur: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <h2 className="text-xl font-bold mb-4">Test du Service PDF</h2>
      
      <div className="space-y-4">
        <div className="bg-gray-50 p-4 rounded-lg">
          <h3 className="font-medium text-gray-900 mb-2">Test du service PDF spécialisé</h3>
          <p className="text-sm text-gray-600">
            Ce test utilise le nouveau service PDF avec gestion d'erreurs améliorée et diagnostic détaillé.
          </p>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
            <div className="flex items-center">
              <i className="fas fa-exclamation-triangle mr-2"></i>
              <span>{error}</span>
            </div>
          </div>
        )}

        {success && (
          <div className="bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded">
            <div className="flex items-center">
              <i className="fas fa-check-circle mr-2"></i>
              <span>Service PDF fonctionnel ! Un fichier de test a été généré.</span>
            </div>
          </div>
        )}

        <button
          onClick={testPDFService}
          disabled={loading}
          className="px-4 py-2 bg-red-600 hover:bg-red-700 disabled:bg-gray-400 text-white rounded-lg transition-colors flex items-center"
        >
          {loading ? (
            <>
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
              Test en cours...
            </>
          ) : (
            <>
              <i className="fas fa-file-pdf mr-2"></i>
              Tester le Service PDF
            </>
          )}
        </button>

        <div className="text-xs text-gray-500">
          <p>Ouvrez la console du navigateur pour voir les logs détaillés.</p>
          <p>Si le test réussit, un fichier "test-pdf-service.pdf" sera téléchargé.</p>
        </div>
      </div>
    </div>
  );
};

export default PDFServiceTest;
