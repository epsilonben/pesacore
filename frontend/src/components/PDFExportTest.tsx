import React, { useState } from 'react';

const PDFExportTest: React.FC = () => {
  const [error, setError] = useState<string>('');
  const [loading, setLoading] = useState(false);

  const testPDFExport = async () => {
    setLoading(true);
    setError('');
    
    try {
      // Test d'import dynamique de jsPDF
      console.log('Test d\'import de jsPDF...');
      
      const jsPDF = (await import('jspdf')).default;
      console.log('jsPDF importé avec succès:', jsPDF);
      
      // Test d'import d'autoTable
      const autoTable = (await import('jspdf-autotable')).default;
      console.log('autoTable importé avec succès:', autoTable);
      
      // Créer un PDF simple
      const doc = new jsPDF();
      console.log('Document PDF créé:', doc);
      
      // Ajouter du texte
      doc.text('Test PDF Export', 20, 20);
      console.log('Texte ajouté au PDF');
      
      // Test d'autoTable
      (doc as any).autoTable({
        head: [['Colonne 1', 'Colonne 2']],
        body: [['Donnée 1', 'Donnée 2']],
        startY: 30,
      });
      console.log('Tableau ajouté au PDF');
      
      // Sauvegarder
      doc.save('test-export.pdf');
      console.log('PDF sauvegardé avec succès');
      
    } catch (err: any) {
      console.error('Erreur détaillée:', err);
      setError(`Erreur: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const testFileSaver = async () => {
    try {
      const { saveAs } = await import('file-saver');
      console.log('file-saver importé avec succès:', saveAs);
      
      const blob = new Blob(['Test content'], { type: 'text/plain' });
      saveAs(blob, 'test-file.txt');
      console.log('Fichier sauvegardé avec file-saver');
    } catch (err: any) {
      console.error('Erreur file-saver:', err);
      setError(`Erreur file-saver: ${err.message}`);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <h2 className="text-xl font-bold mb-4">Test d'Export PDF</h2>
      
      <div className="space-y-4">
        <div className="bg-gray-50 p-4 rounded-lg">
          <h3 className="font-medium text-gray-900 mb-2">Diagnostic</h3>
          <p className="text-sm text-gray-600">
            Ce test vérifie l'import et l'utilisation des packages PDF
          </p>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
            <strong>Erreur:</strong> {error}
          </div>
        )}

        <div className="flex space-x-3">
          <button
            onClick={testPDFExport}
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
                Test PDF
              </>
            )}
          </button>

          <button
            onClick={testFileSaver}
            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors flex items-center"
          >
            <i className="fas fa-download mr-2"></i>
            Test File-Saver
          </button>
        </div>

        <div className="text-xs text-gray-500">
          <p>Ouvrez la console du navigateur pour voir les logs détaillés.</p>
        </div>
      </div>
    </div>
  );
};

export default PDFExportTest;
