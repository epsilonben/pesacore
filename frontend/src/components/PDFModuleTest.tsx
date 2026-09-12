import React, { useState } from 'react';

const PDFModuleTest: React.FC = () => {
  const [error, setError] = useState<string>('');
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);

  const testPDFModules = async () => {
    setLoading(true);
    setError('');
    setSuccess(false);

    try {
      console.log('Test de chargement des modules PDF...');
      
      // Test d'import de jsPDF
      const jsPDFModule = await import('jspdf');
      const jsPDF = jsPDFModule.default;
      console.log('jsPDF chargé:', jsPDF);
      
      // Test d'import d'autoTable
      await import('jspdf-autotable');
      console.log('jspdf-autotable chargé');
      
      // Créer un document de test
      const doc = new jsPDF();
      console.log('Document créé:', doc);
      
      // Vérifier que autoTable est disponible
      if (typeof (doc as any).autoTable === 'function') {
        console.log('autoTable est disponible sur doc');
        
        // Test simple d'autoTable
        (doc as any).autoTable({
          head: [['Test', 'Colonne']],
          body: [['Donnée', 'Test']],
          startY: 20
        });
        console.log('autoTable exécuté avec succès');
        
        // Sauvegarder le test
        doc.save('test-pdf-modules.pdf');
        console.log('PDF de test sauvegardé');
        
        setSuccess(true);
      } else {
        throw new Error('autoTable n\'est pas disponible sur l\'objet doc');
      }
      
    } catch (err: any) {
      console.error('Erreur lors du test:', err);
      setError(`Erreur: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <h2 className="text-xl font-bold mb-4">Test des Modules PDF</h2>
      
      <div className="space-y-4">
        <div className="bg-gray-50 p-4 rounded-lg">
          <h3 className="font-medium text-gray-900 mb-2">Diagnostic des modules</h3>
          <p className="text-sm text-gray-600">
            Ce test vérifie le chargement et l'utilisation des modules jsPDF et jspdf-autotable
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
              <span>Modules PDF chargés et fonctionnels ! Un fichier de test a été généré.</span>
            </div>
          </div>
        )}

        <button
          onClick={testPDFModules}
          disabled={loading}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white rounded-lg transition-colors flex items-center"
        >
          {loading ? (
            <>
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
              Test en cours...
            </>
          ) : (
            <>
              <i className="fas fa-vial mr-2"></i>
              Tester les modules PDF
            </>
          )}
        </button>

        <div className="text-xs text-gray-500">
          <p>Ouvrez la console du navigateur pour voir les logs détaillés.</p>
          <p>Si le test réussit, un fichier "test-pdf-modules.pdf" sera téléchargé.</p>
        </div>
      </div>
    </div>
  );
};

export default PDFModuleTest;
