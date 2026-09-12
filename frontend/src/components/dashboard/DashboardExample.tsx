/**
 * Exemple de tableau de bord avec gestion des permissions
 */
import React from 'react';
import { 
  Users, 
  Scale, 
  BarChart3, 
  Package, 
  Shield, 
  Settings,
  TrendingUp,
  AlertCircle
} from 'lucide-react';
import { usePermissions } from '../common/PermissionGuard';
import { PERMISSIONS } from '../../services/permissions';
import { 
  UserManagementWidget, 
  WeighingWidget, 
  StatisticsWidget, 
  StockWidget,
  QualityWidget,
  AuditWidget,
  AdminWidget
} from './PermissionBasedWidget';

const DashboardExample: React.FC = () => {
  const { 
    hasPermission, 
    getUserRoles,
    getUserPermissions 
  } = usePermissions();

  const userRoles = getUserRoles();
  const userPermissions = getUserPermissions();

  return (
    <div className="dashboard-example">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          Tableau de bord - Gestion des Permissions
        </h1>
        <p className="text-gray-600">
          Exemple d'utilisation du système de permissions dans un tableau de bord
        </p>
      </div>

      {/* Informations sur l'utilisateur connecté */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 mb-8">
        <h2 className="text-lg font-semibold text-blue-900 mb-4 flex items-center">
          <Shield className="w-5 h-5 mr-2" />
          Informations sur vos permissions
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h3 className="font-medium text-blue-800 mb-2">Rôles assignés:</h3>
            <div className="flex flex-wrap gap-2">
              {userRoles.length > 0 ? (
                userRoles.map(role => (
                  <span 
                    key={role.id}
                    className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm"
                  >
                    {role.display_name}
                  </span>
                ))
              ) : (
                <span className="text-gray-500">Aucun rôle assigné</span>
              )}
            </div>
          </div>
          <div>
            <h3 className="font-medium text-blue-800 mb-2">Permissions ({userPermissions.length}):</h3>
            <div className="text-sm text-blue-700">
              {userPermissions.length > 0 ? (
                <div className="max-h-20 overflow-y-auto">
                  {userPermissions.map(permission => (
                    <div key={permission.id} className="flex items-center justify-between py-1">
                      <span>{permission.name}</span>
                      <span className={`px-2 py-1 rounded text-xs ${
                        permission.access_level === 'ADMIN' ? 'bg-red-100 text-red-800' :
                        permission.access_level === 'WRITE' ? 'bg-yellow-100 text-yellow-800' :
                        permission.access_level === 'DELETE' ? 'bg-teal-100 text-teal-800' :
                        'bg-green-100 text-green-800'
                      }`}>
                        {permission.access_level}
                      </span>
                    </div>
                  ))}
                </div>
              ) : (
                <span className="text-gray-500">Aucune permission</span>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Widgets basés sur les permissions */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        
        {/* Widget de gestion des utilisateurs */}
        <UserManagementWidget title="Gestion des Utilisateurs">
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Utilisateurs actifs</span>
              <span className="text-2xl font-bold text-blue-600">24</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Nouveaux cette semaine</span>
              <span className="text-lg font-semibold text-green-600">+3</span>
            </div>
            {hasPermission(PERMISSIONS.USER_MANAGEMENT_CREATE) && (
              <button className="w-full bg-blue-600 text-white py-2 px-4 rounded-lg hover:bg-blue-700 transition-colors">
                <Users className="w-4 h-4 inline mr-2" />
                Créer un utilisateur
              </button>
            )}
          </div>
        </UserManagementWidget>

        {/* Widget de pesée */}
        <WeighingWidget title="Pesées">
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Pesées aujourd'hui</span>
              <span className="text-2xl font-bold text-green-600">156</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">En attente</span>
              <span className="text-lg font-semibold text-yellow-600">12</span>
            </div>
            {hasPermission(PERMISSIONS.WEIGHING_CREATE) && (
              <button className="w-full bg-green-600 text-white py-2 px-4 rounded-lg hover:bg-green-700 transition-colors">
                <Scale className="w-4 h-4 inline mr-2" />
                Nouvelle pesée
              </button>
            )}
          </div>
        </WeighingWidget>

        {/* Widget de statistiques */}
        <StatisticsWidget title="Statistiques">
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Volume total</span>
              <span className="text-2xl font-bold text-purple-600">2.4T</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Tendances</span>
              <TrendingUp className="w-5 h-5 text-green-500" />
            </div>
            {hasPermission(PERMISSIONS.STATISTICS_EXPORT) && (
              <button className="w-full bg-purple-600 text-white py-2 px-4 rounded-lg hover:bg-purple-700 transition-colors">
                <BarChart3 className="w-4 h-4 inline mr-2" />
                Exporter les données
              </button>
            )}
          </div>
        </StatisticsWidget>

        {/* Widget de stock */}
        <StockWidget title="Gestion du Stock">
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Produits en stock</span>
              <span className="text-2xl font-bold text-signal-teal">89</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Stock faible</span>
              <span className="text-lg font-semibold text-red-600">5</span>
            </div>
            {hasPermission(PERMISSIONS.STOCK_MANAGE_MOVEMENTS) && (
              <button className="w-full bg-signal-teal text-white py-2 px-4 rounded-lg hover:bg-signal-teal-dark transition-colors">
                <Package className="w-4 h-4 inline mr-2" />
                Gérer les mouvements
              </button>
            )}
          </div>
        </StockWidget>

        {/* Widget de qualité */}
        <QualityWidget title="Contrôle Qualité">
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Analyses en cours</span>
              <span className="text-2xl font-bold text-indigo-600">8</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">En attente validation</span>
              <span className="text-lg font-semibold text-yellow-600">3</span>
            </div>
            {hasPermission(PERMISSIONS.QUALITY_ANALYSIS_APPROVE) && (
              <button className="w-full bg-indigo-600 text-white py-2 px-4 rounded-lg hover:bg-indigo-700 transition-colors">
                <Shield className="w-4 h-4 inline mr-2" />
                Valider les analyses
              </button>
            )}
          </div>
        </QualityWidget>

        {/* Widget d'audit */}
        <AuditWidget title="Audit & Logs">
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Logs aujourd'hui</span>
              <span className="text-2xl font-bold text-gray-600">1,234</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Alertes</span>
              <div className="flex items-center">
                <AlertCircle className="w-4 h-4 text-red-500 mr-1" />
                <span className="text-lg font-semibold text-red-600">2</span>
              </div>
            </div>
            {hasPermission(PERMISSIONS.AUDIT_LOGS) && (
              <button className="w-full bg-gray-600 text-white py-2 px-4 rounded-lg hover:bg-gray-700 transition-colors">
                <Settings className="w-4 h-4 inline mr-2" />
                Consulter les logs
              </button>
            )}
          </div>
        </AuditWidget>

        {/* Widget d'administration (pour les superutilisateurs) */}
        <AdminWidget title="Administration Système">
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Système</span>
              <span className="text-sm text-green-600">Opérationnel</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Base de données</span>
              <span className="text-sm text-green-600">Connectée</span>
            </div>
            <button className="w-full bg-red-600 text-white py-2 px-4 rounded-lg hover:bg-red-700 transition-colors">
              <Settings className="w-4 h-4 inline mr-2" />
              Configuration avancée
            </button>
          </div>
        </AdminWidget>
      </div>

      {/* Section de test des permissions */}
      <div className="mt-8 bg-gray-50 rounded-lg p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">
          Test des permissions
        </h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {[
            { key: 'USER_MANAGEMENT_VIEW', label: 'Voir les utilisateurs' },
            { key: 'WEIGHING_CREATE', label: 'Créer des pesées' },
            { key: 'STATISTICS_EXPORT', label: 'Exporter les statistiques' },
            { key: 'STOCK_MANAGE_MOVEMENTS', label: 'Gérer le stock' },
            { key: 'QUALITY_ANALYSIS_APPROVE', label: 'Approuver les analyses' },
            { key: 'AUDIT_LOGS', label: 'Consulter les logs' },
            { key: 'SYSTEM_CONFIG_VIEW', label: 'Configuration système' },
            { key: 'USER_MANAGEMENT_ASSIGN_ROLES', label: 'Assigner des rôles' }
          ].map(({ key, label }) => (
            <div key={key} className="flex items-center">
              <div className={`w-3 h-3 rounded-full mr-2 ${
                hasPermission(PERMISSIONS[key as keyof typeof PERMISSIONS]) 
                  ? 'bg-green-500' 
                  : 'bg-red-500'
              }`}></div>
              <span className="text-sm text-gray-700">{label}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default DashboardExample;
