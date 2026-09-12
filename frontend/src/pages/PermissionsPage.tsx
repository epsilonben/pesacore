/**
 * Page de gestion des permissions et rôles
 */
import React, { useState, useEffect } from 'react';
import { 
  Shield, 
  Users, 
  Settings, 
  Edit, 
  Trash2, 
  Search
} from 'lucide-react';
import { PermissionGuard } from '../components/common/PermissionGuard';
import { PERMISSIONS } from '../services/permissions';
import { permissionService, Permission, Role } from '../services/permissions';

const PermissionsPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'permissions' | 'roles' | 'assignments'>('permissions');
  const [permissions, setPermissions] = useState<Permission[]>([]);
  const [roles, setRoles] = useState<Role[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState<string>('');


  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [permissionsData, rolesData] = await Promise.all([
        permissionService.getAllPermissions(),
        permissionService.getAllRoles()
      ]);
      
      setPermissions(permissionsData);
      setRoles(rolesData);
    } catch (error) {
      console.error('Erreur lors du chargement des données:', error);
    } finally {
      setLoading(false);
    }
  };

  const filteredPermissions = permissions.filter(permission => {
    const matchesSearch = permission.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         permission.description.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesCategory = !selectedCategory || permission.category === selectedCategory;
    return matchesSearch && matchesCategory;
  });

  const categories = [...new Set(permissions.map(p => p.category))];

  const getAccessLevelColor = (level: string) => {
    switch (level) {
      case 'ADMIN': return 'bg-red-100 text-red-800';
      case 'WRITE': return 'bg-yellow-100 text-yellow-800';
      case 'DELETE': return 'bg-orange-100 text-orange-800';
      case 'READ': return 'bg-green-100 text-green-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Chargement des permissions...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="permissions-page">
      <div className="page-header mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 flex items-center">
              <Shield className="w-8 h-8 mr-3 text-blue-600" />
              Gestion des Permissions
            </h1>
            <p className="text-gray-600 mt-2">
              Gérez les permissions et rôles des utilisateurs
            </p>
          </div>
        </div>
      </div>

      {/* Onglets */}
      <div className="mb-6">
        <div className="border-b border-gray-200">
          <nav className="-mb-px flex space-x-8">
            <button
              onClick={() => setActiveTab('permissions')}
              className={`py-2 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'permissions'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <Shield className="w-4 h-4 inline mr-2" />
              Permissions
            </button>
            <button
              onClick={() => setActiveTab('roles')}
              className={`py-2 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'roles'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <Users className="w-4 h-4 inline mr-2" />
              Rôles
            </button>
            <button
              onClick={() => setActiveTab('assignments')}
              className={`py-2 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'assignments'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <Settings className="w-4 h-4 inline mr-2" />
              Assignations
            </button>
          </nav>
        </div>
      </div>

      {/* Contenu des onglets */}
      {activeTab === 'permissions' && (
        <div className="permissions-tab">
          {/* Filtres */}
          <div className="mb-6 flex flex-col sm:flex-row gap-4">
            <div className="flex-1">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                <input
                  type="text"
                  placeholder="Rechercher une permission..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent w-full"
                />
              </div>
            </div>
            <div className="sm:w-48">
              <select
                value={selectedCategory}
                onChange={(e) => setSelectedCategory(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                <option value="">Toutes les catégories</option>
                {categories.map(category => (
                  <option key={category} value={category}>
                    {category}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Liste des permissions */}
          <div className="grid gap-4">
            {filteredPermissions.map(permission => (
              <div key={permission.id} className="bg-white rounded-lg border border-gray-200 p-6 hover:shadow-md transition-shadow">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <h3 className="text-lg font-semibold text-gray-900">
                        {permission.name}
                      </h3>
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${getAccessLevelColor(permission.access_level)}`}>
                        {permission.access_level}
                      </span>
                    </div>
                    <p className="text-gray-600 mb-2">{permission.description}</p>
                    <div className="flex items-center gap-4 text-sm text-gray-500">
                      <span className="flex items-center">
                        <span className="font-medium">Code:</span> {permission.code}
                      </span>
                      <span className="flex items-center">
                        <span className="font-medium">Catégorie:</span> {permission.category}
                      </span>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <PermissionGuard permission={PERMISSIONS.USER_MANAGEMENT_EDIT}>
                      <button className="p-2 text-gray-400 hover:text-blue-600 transition-colors">
                        <Edit className="w-4 h-4" />
                      </button>
                    </PermissionGuard>
                    <PermissionGuard permission={PERMISSIONS.USER_MANAGEMENT_DELETE}>
                      <button className="p-2 text-gray-400 hover:text-red-600 transition-colors">
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </PermissionGuard>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {activeTab === 'roles' && (
        <div className="roles-tab">
          <div className="grid gap-6">
            {roles.map(role => (
              <div key={role.id} className="bg-white rounded-lg border border-gray-200 p-6 hover:shadow-md transition-shadow">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <h3 className="text-lg font-semibold text-gray-900">
                        {role.display_name}
                      </h3>
                      <span className="px-2 py-1 bg-blue-100 text-blue-800 rounded-full text-xs font-medium">
                        {role.permissions_count} permissions
                      </span>
                      <span className="px-2 py-1 bg-green-100 text-green-800 rounded-full text-xs font-medium">
                        {role.users_count} utilisateurs
                      </span>
                    </div>
                    <p className="text-gray-600 mb-4">{role.description}</p>
                    <div className="text-sm text-gray-500">
                      <span className="font-medium">Code:</span> {role.name}
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <PermissionGuard permission={PERMISSIONS.USER_MANAGEMENT_EDIT}>
                      <button className="p-2 text-gray-400 hover:text-blue-600 transition-colors">
                        <Edit className="w-4 h-4" />
                      </button>
                    </PermissionGuard>
                    <PermissionGuard permission={PERMISSIONS.USER_MANAGEMENT_DELETE}>
                      <button className="p-2 text-gray-400 hover:text-red-600 transition-colors">
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </PermissionGuard>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {activeTab === 'assignments' && (
        <div className="assignments-tab">
          <div className="text-center py-12">
            <Settings className="w-16 h-16 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">
              Gestion des assignations
            </h3>
            <p className="text-gray-600">
              Cette fonctionnalité sera bientôt disponible
            </p>
          </div>
        </div>
      )}
    </div>
  );
};

export default PermissionsPage;
