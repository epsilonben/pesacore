import React, { useState } from 'react';
import SearchableSelect from './SearchableSelect';
import AddButton from './AddButton';
import VehicleInfoSection from './VehicleInfoSection';
import OriginSection from './OriginSection';
import DestinationSection from './DestinationSection';
import ClientSupplierSection from './ClientSupplierSection';
import QualityAnalysisSection from './QualityAnalysisSection';

const ComponentTest: React.FC = () => {
  const [testData, setTestData] = useState({
    vehicule: '',
    remorque: '',
    transporteur: '',
    chauffeur: '',
    provenance: '',
    connaissement: '',
    destination: '',
    magasin: '',
    numeroLot: '',
    client: '',
    fournisseur: '',
    exportateur: '',
    numeroTransfert: '',
    sticker: '',
    nbSacsDeclares: 0,
    nbSacsSains: 0,
    nbSacsRecond: 0,
    nbSacsHumides: 0,
    nbSacsDechires: 0,
    observations: ''
  });

  const handleInputChange = (field: string, value: any) => {
    setTestData(prev => ({ ...prev, [field]: value }));
  };

  return (
    <div className="p-6 max-w-6xl mx-auto space-y-8">
      <h1 className="text-2xl font-bold text-center mb-8">Test des Composants</h1>
      
      {/* Test SearchableSelect simple */}
      <div className="bg-white p-6 rounded-lg shadow">
        <h2 className="text-lg font-semibold mb-4">Test SearchableSelect Simple</h2>
        <SearchableSelect
          value={testData.vehicule}
          onChange={(value) => handleInputChange('vehicule', value)}
          options={[
            { value: 'test1', label: 'Option de test 1' },
            { value: 'test2', label: 'Option de test 2' },
            { value: 'test3', label: 'Option de test 3' }
          ]}
          placeholder="Sélectionner une option de test"
          label="Test simple"
        />
      </div>

      {/* Test AddButton */}
      <div className="bg-white p-6 rounded-lg shadow">
        <h2 className="text-lg font-semibold mb-4">Test AddButton</h2>
        <div className="flex space-x-4">
          <AddButton tooltip="Ajouter un élément de test" />
          <AddButton tooltip="Autre bouton d'ajout" />
        </div>
      </div>

      {/* Test VehicleInfoSection */}
      <div className="bg-white p-6 rounded-lg shadow">
        <h2 className="text-lg font-semibold mb-4">Test VehicleInfoSection</h2>
        <VehicleInfoSection
          formData={{
            vehicule: testData.vehicule,
            remorque: testData.remorque,
            transporteur: testData.transporteur,
            chauffeur: testData.chauffeur
          }}
          onInputChange={handleInputChange}
        />
      </div>

      {/* Test OriginSection et DestinationSection */}
      <div className="bg-white p-6 rounded-lg shadow">
        <h2 className="text-lg font-semibold mb-4">Test Sections Origine/Destination</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <OriginSection
            formData={{
              provenance: testData.provenance,
              connaissement: testData.connaissement
            }}
            onInputChange={handleInputChange}
          />
          <DestinationSection
            formData={{
              destination: testData.destination,
              magasin: testData.magasin,
              numeroLot: testData.numeroLot
            }}
            onInputChange={handleInputChange}
          />
        </div>
      </div>

      {/* Test ClientSupplierSection */}
      <div className="bg-white p-6 rounded-lg shadow">
        <h2 className="text-lg font-semibold mb-4">Test ClientSupplierSection</h2>
        <ClientSupplierSection
          formData={{
            client: testData.client,
            fournisseur: testData.fournisseur,
            exportateur: testData.exportateur
          }}
          onInputChange={handleInputChange}
        />
      </div>

      {/* Test QualityAnalysisSection */}
      <div className="bg-white p-6 rounded-lg shadow">
        <h2 className="text-lg font-semibold mb-4">Test QualityAnalysisSection</h2>
        <QualityAnalysisSection
          formData={{
            nbSacsDeclares: testData.nbSacsDeclares,
            nbSacsSains: testData.nbSacsSains,
            nbSacsRecond: testData.nbSacsRecond,
            nbSacsHumides: testData.nbSacsHumides,
            nbSacsDechires: testData.nbSacsDechires,
            nbSacsRejetes: 0,
            nbSacsAcceptes: 0,
            poidsAcceptes: 0,
            observations: testData.observations
          }}
          onInputChange={handleInputChange}
        />
      </div>

      {/* Affichage des données */}
      <div className="bg-gray-100 p-6 rounded-lg">
        <h2 className="text-lg font-semibold mb-4">Données du formulaire</h2>
        <pre className="text-xs bg-white p-4 rounded overflow-auto">
          {JSON.stringify(testData, null, 2)}
        </pre>
      </div>
    </div>
  );
};

export default ComponentTest;
