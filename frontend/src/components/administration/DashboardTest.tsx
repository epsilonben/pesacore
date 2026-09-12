import React from 'react';
import DashboardStats from './DashboardStats';

const DashboardTest: React.FC = () => {
  // Site de test pour simuler un site actif
  const testSite = {
    id: 1,
    code: 'TEST',
    name: 'Site de Test',
    site_type: 'STANDARD',
    address: '123 Rue Test, Ville Test',
    is_active: true,
    tenant: {
      id: 1,
      name: 'Tenant de Test',
      code: 'TEST_TENANT'
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-7xl mx-auto">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">
          Test du Dashboard Multi-Site
        </h1>
        
        <div className="bg-white rounded-lg shadow p-6 mb-8">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">
            Informations de test
          </h2>
          <p className="text-gray-600 mb-2">
            Ce composant teste l'affichage du dashboard avec des données simulées.
          </p>
          <p className="text-gray-600 mb-4">
            Assurez-vous que l'API backend est accessible et que vous êtes authentifié.
          </p>
          
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <h3 className="font-medium text-blue-900 mb-2">Site de test actif :</h3>
            <p className="text-sm text-blue-800">
              {testSite.name} ({testSite.code}) - {testSite.tenant.name}
            </p>
          </div>
        </div>

        {/* Dashboard avec site de test */}
        <DashboardStats currentSite={testSite} />

        {/* Dashboard sans site actif */}
        <div className="mt-8">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">
            Dashboard sans site actif
          </h2>
          <DashboardStats />
        </div>
      </div>
    </div>
  );
};

export default DashboardTest;
