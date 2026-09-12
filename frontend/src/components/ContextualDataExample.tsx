import React from 'react';
import { useContextualWeighings, useContextualStock, useContextualUsers } from '@/hooks/useContextualData';
import { useContextFiltering } from '@/utils/contextFiltering';

/**
 * Composant d'exemple montrant l'utilisation du filtrage contextuel
 */
const ContextualDataExample: React.FC = () => {
  const { context } = useContextFiltering();
  
  // Récupération des données avec filtrage contextuel automatique
  const { 
    data: weighingsData, 
    loading: weighingsLoading, 
    error: weighingsError 
  } = useContextualWeighings({ limit: 10 });
  
  const { 
    data: stockData, 
    loading: stockLoading, 
    error: stockError 
  } = useContextualStock({ limit: 10 });
  
  const { 
    data: usersData, 
    loading: usersLoading, 
    error: usersError 
  } = useContextualUsers({ limit: 10 });

  const getContextDescription = () => {
    switch (context.level) {
      case 'PLATFORM':
        return '🔧 Plateforme - Accès à toutes les données';
      case 'TENANT':
        return `🏢 Tenant (${context.tenantCode}) - Données du tenant uniquement`;
      case 'SITE':
        return `🏭 Site (${context.siteCode}) - Données du site uniquement`;
      case 'OPERATIONAL':
        return `⚙️ Opérationnel (${context.siteCode}) - Données du site uniquement`;
      default:
        return '❓ Contexte inconnu';
    }
  };

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h3 className="text-lg font-semibold mb-4">📊 Exemple de Filtrage Contextuel</h3>
      
      {/* Informations de contexte */}
      <div className="mb-6 p-4 bg-blue-50 rounded-lg">
        <h4 className="font-medium text-blue-800 mb-2">Contexte de l'utilisateur</h4>
        <p className="text-blue-700">{getContextDescription()}</p>
        <div className="mt-2 text-sm text-blue-600">
          <div>• Tenant: {context.tenantCode || 'N/A'}</div>
          <div>• Site: {context.siteCode || 'N/A'}</div>
          <div>• Accès tous tenants: {context.canAccessAllTenants ? '✅' : '❌'}</div>
          <div>• Accès tous sites: {context.canAccessAllSites ? '✅' : '❌'}</div>
        </div>
      </div>

      {/* Données filtrées */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Pesées */}
        <div className="bg-gray-50 rounded-lg p-4">
          <h5 className="font-medium text-gray-800 mb-2">Pesées</h5>
          {weighingsLoading && <p className="text-sm text-gray-500">Chargement...</p>}
          {weighingsError && <p className="text-sm text-red-500">Erreur: {weighingsError}</p>}
          {weighingsData && (
            <div>
              <p className="text-sm text-gray-600">
                {weighingsData.count} pesées trouvées
              </p>
              <p className="text-xs text-gray-500 mt-1">
                (filtrées selon le contexte)
              </p>
            </div>
          )}
        </div>

        {/* Stock */}
        <div className="bg-gray-50 rounded-lg p-4">
          <h5 className="font-medium text-gray-800 mb-2">Stock</h5>
          {stockLoading && <p className="text-sm text-gray-500">Chargement...</p>}
          {stockError && <p className="text-sm text-red-500">Erreur: {stockError}</p>}
          {stockData && (
            <div>
              <p className="text-sm text-gray-600">
                {stockData.count} articles trouvés
              </p>
              <p className="text-xs text-gray-500 mt-1">
                (filtrés selon le contexte)
              </p>
            </div>
          )}
        </div>

        {/* Utilisateurs */}
        <div className="bg-gray-50 rounded-lg p-4">
          <h5 className="font-medium text-gray-800 mb-2">Utilisateurs</h5>
          {usersLoading && <p className="text-sm text-gray-500">Chargement...</p>}
          {usersError && <p className="text-sm text-red-500">Erreur: {usersError}</p>}
          {usersData && (
            <div>
              <p className="text-sm text-gray-600">
                {usersData.count} utilisateurs trouvés
              </p>
              <p className="text-xs text-gray-500 mt-1">
                (filtrés selon le contexte)
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Explication */}
      <div className="mt-6 p-4 bg-green-50 rounded-lg">
        <h5 className="font-medium text-green-800 mb-2">Comment ça marche ?</h5>
        <ul className="text-sm text-green-700 space-y-1">
          <li>• <strong>Plateforme:</strong> Voit toutes les données de tous les tenants et sites</li>
          <li>• <strong>Tenant:</strong> Voit uniquement les données de son tenant (tous les sites)</li>
          <li>• <strong>Site:</strong> Voit uniquement les données de son site</li>
          <li>• <strong>Opérationnel:</strong> Voit uniquement les données de son site assigné</li>
        </ul>
      </div>
    </div>
  );
};

export default ContextualDataExample;
