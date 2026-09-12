import React, { useState } from 'react';
import { Play, AlertCircle, CheckCircle, Loader } from 'lucide-react';
import sitesService from '../../services/sites';
import userService from '../../services/users';

const ServicesTest: React.FC = () => {
  const [testResults, setTestResults] = useState<{
    sites: { loading: boolean; success?: boolean; data?: any; error?: string };
    roles: { loading: boolean; success?: boolean; data?: any; error?: string };
  }>({
    sites: { loading: false },
    roles: { loading: false }
  });

  const testSitesService = async () => {
    setTestResults(prev => ({ ...prev, sites: { loading: true } }));
    try {
      const data = await sitesService.getSites();
      setTestResults(prev => ({
        ...prev,
        sites: { loading: false, success: true, data }
      }));
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Erreur inconnue';
      setTestResults(prev => ({
        ...prev,
        sites: { loading: false, success: false, error: errorMessage }
      }));
    }
  };

  const testRolesService = async () => {
    setTestResults(prev => ({ ...prev, roles: { loading: true } }));
    try {
      const data = await userService.getRoles();
      setTestResults(prev => ({
        ...prev,
        roles: { loading: false, success: true, data }
      }));
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Erreur inconnue';
      setTestResults(prev => ({
        ...prev,
        roles: { loading: false, success: false, error: errorMessage }
      }));
    }
  };

  const testAllServices = async () => {
    await Promise.all([testSitesService(), testRolesService()]);
  };

  return (
    <div className="max-w-4xl mx-auto p-6 space-y-6">
      <div className="bg-white rounded-2xl border shadow-sm p-6">
        <h2 className="text-2xl font-bold text-gray-900 mb-6">Test des Services</h2>
        
        {/* Boutons de test */}
        <div className="flex gap-3 mb-6">
          <button
            onClick={testAllServices}
            className="inline-flex items-center gap-2 rounded-lg px-4 py-2 font-medium bg-blue-600 text-white hover:bg-blue-700 transition-colors"
          >
            <Play className="h-4 w-4" />
            Tester tous les services
          </button>
          
          <button
            onClick={testSitesService}
            className="inline-flex items-center gap-2 rounded-lg px-4 py-2 font-medium bg-green-600 text-white hover:bg-green-700 transition-colors"
          >
            <Play className="h-4 w-4" />
            Tester Sites
          </button>
          
          <button
            onClick={testRolesService}
            className="inline-flex items-center gap-2 rounded-lg px-4 py-2 font-medium bg-purple-600 text-white hover:bg-purple-700 transition-colors"
          >
            <Play className="h-4 w-4" />
            Tester Rôles
          </button>
        </div>

        {/* Résultats des tests */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {/* Test Sites */}
          <div className="p-4 border rounded-lg">
            <h3 className="font-medium text-gray-800 mb-3">Service Sites</h3>
            
            {testResults.sites.loading && (
              <div className="flex items-center gap-2 text-blue-600">
                <Loader className="h-4 w-4 animate-spin" />
                Test en cours...
              </div>
            )}
            
            {testResults.sites.success && (
              <div className="space-y-2">
                <div className="flex items-center gap-2 text-green-600">
                  <CheckCircle className="h-4 w-4" />
                  <span className="font-medium">Succès !</span>
                </div>
                <div className="text-sm text-gray-600">
                  <strong>Données reçues :</strong> {testResults.sites.data?.length || 0} sites
                </div>
                {testResults.sites.data && testResults.sites.data.length > 0 && (
                  <div className="text-xs text-gray-500 bg-gray-50 p-2 rounded">
                    <strong>Premier site :</strong> {testResults.sites.data[0].name} ({testResults.sites.data[0].code})
                  </div>
                )}
              </div>
            )}
            
            {testResults.sites.error && (
              <div className="space-y-2">
                <div className="flex items-center gap-2 text-red-600">
                  <AlertCircle className="h-4 w-4" />
                  <span className="font-medium">Erreur</span>
                </div>
                <div className="text-sm text-red-600 bg-red-50 p-2 rounded">
                  {testResults.sites.error}
                </div>
              </div>
            )}
          </div>

          {/* Test Rôles */}
          <div className="p-4 border rounded-lg">
            <h3 className="font-medium text-gray-800 mb-3">Service Rôles</h3>
            
            {testResults.roles.loading && (
              <div className="flex items-center gap-2 text-blue-600">
                <Loader className="h-4 w-4 animate-spin" />
                Test en cours...
              </div>
            )}
            
            {testResults.roles.success && (
              <div className="space-y-2">
                <div className="flex items-center gap-2 text-green-600">
                  <CheckCircle className="h-4 w-4" />
                  <span className="font-medium">Succès !</span>
                </div>
                <div className="text-sm text-gray-600">
                  <strong>Données reçues :</strong> {testResults.roles.data?.length || 0} rôles
                </div>
                {testResults.roles.data && testResults.roles.data.length > 0 && (
                  <div className="text-xs text-gray-500 bg-gray-50 p-2 rounded">
                    <strong>Premier rôle :</strong> {testResults.roles.data[0].label} ({testResults.roles.data[0].key})
                  </div>
                )}
              </div>
            )}
            
            {testResults.roles.error && (
              <div className="space-y-2">
                <div className="flex items-center gap-2 text-red-600">
                  <AlertCircle className="h-4 w-4" />
                  <span className="font-medium">Erreur</span>
                </div>
                <div className="text-sm text-red-600 bg-red-50 p-2 rounded">
                  {testResults.roles.error}
                </div>
              </div>
            )}
          </div>
        </div>

                 {/* Informations de débogage */}
         <div className="mt-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
           <h3 className="font-medium text-blue-800 mb-2">Informations de débogage</h3>
           <div className="text-sm text-blue-700 space-y-1">
             <div><strong>URL API :</strong> {(import.meta as any).env?.VITE_API_BASE_URL || 'Non définie'}</div>
             <div><strong>Endpoint Sites :</strong> /api/v1/sites/</div>
             <div><strong>Endpoint Rôles :</strong> /api/v1/auth/roles/</div>
             <div><strong>Timestamp :</strong> {new Date().toLocaleString()}</div>
           </div>
         </div>
         
         {/* Informations sur les rôles temporaires */}
         <div className="mt-4 p-4 bg-amber-50 border border-amber-200 rounded-lg">
           <h3 className="font-medium text-amber-800 mb-2">ℹ️ Rôles Temporaires</h3>
           <div className="text-sm text-amber-700 space-y-1">
             <div>
               <strong>Statut :</strong> 
               <span className="text-amber-800 font-medium">Actifs (Fallback)</span>
             </div>
             <div>
               <strong>Raison :</strong> L'endpoint backend /auth/roles/ n'est pas encore implémenté
             </div>
             <div>
               <strong>Rôles disponibles :</strong> ADMIN, SUPERVISEUR, OPERATEUR, LECTEUR
             </div>
             <div className="text-xs text-amber-600 mt-2">
               💡 Ces rôles sont utilisés temporairement pour permettre le développement du frontend
             </div>
           </div>
         </div>
      </div>
    </div>
  );
};

export default ServicesTest;
