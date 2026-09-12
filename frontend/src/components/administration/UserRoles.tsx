import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { 
  ArrowLeftIcon,
  UserIcon,
  BuildingOfficeIcon,
  ShieldCheckIcon,
  PlusIcon,
  PencilIcon,
  TrashIcon,
  CheckCircleIcon,
  XCircleIcon,
  ClockIcon,
  MapPinIcon
} from '@heroicons/react/24/outline';
import { useToast, ToastContainer } from '../common/Toast';
import Dialog from '../common/Dialog';

interface UserRoleData {
  id: string;
  username: string;
  name: string;
  sites: Array<{
    id: string;
    name: string;
    code: string;
    role: string;
    assigned_at: string;
    permissions: string[];
    is_active: boolean;
  }>;
  available_roles: Array<{
    id: string;
    key: string;
    label: string;
    description: string;
    permissions: string[];
  }>;
}

const UserRoles: React.FC = () => {
  const { userId } = useParams<{ userId: string }>();
  const { toasts, showSuccess, showError } = useToast();
  
  const [user, setUser] = useState<UserRoleData | null>(null);
  const [loading, setLoading] = useState(true);
  const [showAddRoleDialog, setShowAddRoleDialog] = useState(false);
  const [showEditRoleDialog, setShowEditRoleDialog] = useState(false);
  const [selectedSite, setSelectedSite] = useState<any>(null);
  const [selectedRole, setSelectedRole] = useState('');

  useEffect(() => {
    if (userId) {
      loadUserData();
    }
  }, [userId]);

  const loadUserData = async () => {
    try {
      setLoading(true);
      // Simuler le chargement des données utilisateur
      const mockUser: UserRoleData = {
        id: userId!,
        username: 'john.doe',
        name: 'John Doe',
        sites: [
          {
            id: '1',
            name: 'Site Principal',
            code: 'SP001',
            role: 'Administrateur',
            assigned_at: '2024-01-15T10:00:00Z',
            permissions: ['read', 'write', 'delete', 'admin'],
            is_active: true
          },
          {
            id: '2',
            name: 'Site Secondaire',
            code: 'SS002',
            role: 'Superviseur',
            assigned_at: '2024-01-16T11:00:00Z',
            permissions: ['read', 'write'],
            is_active: true
          },
          {
            id: '3',
            name: 'Site Tertiaire',
            code: 'ST003',
            role: 'Opérateur',
            assigned_at: '2024-01-17T12:00:00Z',
            permissions: ['read'],
            is_active: false
          }
        ],
        available_roles: [
          {
            id: '1',
            key: 'ADMIN',
            label: 'Administrateur',
            description: 'Accès complet à toutes les fonctionnalités',
            permissions: ['read', 'write', 'delete', 'admin']
          },
          {
            id: '2',
            key: 'SUPERVISEUR',
            label: 'Superviseur',
            description: 'Gestion et supervision des opérations',
            permissions: ['read', 'write', 'supervise']
          },
          {
            id: '3',
            key: 'OPERATEUR',
            label: 'Opérateur',
            description: 'Exécution des tâches opérationnelles',
            permissions: ['read', 'execute']
          },
          {
            id: '4',
            key: 'CONTROLEUR',
            label: 'Contrôleur Qualité',
            description: 'Contrôle et validation des processus',
            permissions: ['read', 'validate', 'control']
          }
        ]
      };
      
      setUser(mockUser);
    } catch (error) {
      console.error('Erreur lors du chargement de l\'utilisateur:', error);
      showError('Erreur', 'Impossible de charger les données de l\'utilisateur');
    } finally {
      setLoading(false);
    }
  };

  const handleAddRole = async () => {
    if (!selectedSite || !selectedRole) return;
    
    try {
      // Appel API pour ajouter le rôle
      showSuccess('Succès', 'Rôle ajouté avec succès');
      setShowAddRoleDialog(false);
      setSelectedSite(null);
      setSelectedRole('');
      await loadUserData(); // Recharger les données
    } catch (error: any) {
      console.error('Erreur lors de l\'ajout du rôle:', error);
      showError('Erreur', `Impossible d'ajouter le rôle: ${error.message || 'Erreur inconnue'}`);
    }
  };

  const handleEditRole = async () => {
    if (!selectedSite || !selectedRole) return;
    
    try {
      // Appel API pour modifier le rôle
      showSuccess('Succès', 'Rôle modifié avec succès');
      setShowEditRoleDialog(false);
      setSelectedSite(null);
      setSelectedRole('');
      await loadUserData(); // Recharger les données
    } catch (error: any) {
      console.error('Erreur lors de la modification du rôle:', error);
      showError('Erreur', `Impossible de modifier le rôle: ${error.message || 'Erreur inconnue'}`);
    }
  };

  const handleRemoveRole = async (_siteId: string) => {
    if (window.confirm('Êtes-vous sûr de vouloir retirer ce rôle ?')) {
      try {
        // Appel API pour retirer le rôle
        showSuccess('Succès', 'Rôle retiré avec succès');
        await loadUserData(); // Recharger les données
      } catch (error: any) {
        console.error('Erreur lors de la suppression du rôle:', error);
        showError('Erreur', `Impossible de retirer le rôle: ${error.message || 'Erreur inconnue'}`);
      }
    }
  };

  const getPermissionColor = (permission: string) => {
    switch (permission) {
      case 'admin':
        return 'bg-red-100 text-red-800';
      case 'write':
        return 'bg-blue-100 text-blue-800';
      case 'read':
        return 'bg-green-100 text-green-800';
      case 'delete':
        return 'bg-teal-100 text-teal-800';
      case 'validate':
        return 'bg-purple-100 text-purple-800';
      case 'control':
        return 'bg-indigo-100 text-indigo-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-signal-teal"></div>
      </div>
    );
  }

  if (!user) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">Utilisateur non trouvé</h2>
          <Link
            to="/administration/users"
            className="text-signal-teal hover:text-signal-teal-dark"
          >
            Retour à la liste
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center">
              <Link
                to="/administration/users"
                className="mr-4 p-2 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100"
              >
                <ArrowLeftIcon className="h-5 w-5" />
              </Link>
              <UserIcon className="w-8 h-8 text-signal-teal mr-3" />
              <div>
                <h1 className="text-2xl font-bold text-gray-900">Rôles par site</h1>
                <div className="flex items-center gap-3 text-sm text-gray-600">
                  <span className="font-medium">{user.name}</span>
                  <span>• @{user.username}</span>
                </div>
              </div>
            </div>
            
            <div className="flex items-center gap-3">
              <button
                onClick={() => setShowAddRoleDialog(true)}
                className="inline-flex items-center gap-2 rounded-xl px-4 py-2 text-sm font-medium bg-signal-teal text-white hover:bg-signal-teal-dark shadow-sm hover:shadow transition-all"
              >
                <PlusIcon className="h-4 w-4" />
                Assigner un rôle
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Contenu principal */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="space-y-6">
          {/* Résumé des rôles */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
            <div className="bg-white rounded-xl p-6 shadow-sm">
              <div className="flex items-center mb-2">
                <BuildingOfficeIcon className="w-8 h-8 text-blue-600 mr-3" />
                <div>
                  <p className="text-sm text-gray-600">Sites assignés</p>
                  <p className="text-2xl font-bold text-gray-900">{user.sites.length}</p>
                </div>
              </div>
            </div>

            <div className="bg-white rounded-xl p-6 shadow-sm">
              <div className="flex items-center mb-2">
                <ShieldCheckIcon className="w-8 h-8 text-green-600 mr-3" />
                <div>
                  <p className="text-sm text-gray-600">Rôles actifs</p>
                  <p className="text-2xl font-bold text-gray-900">
                    {user.sites.filter(site => site.is_active).length}
                  </p>
                </div>
              </div>
            </div>

            <div className="bg-white rounded-xl p-6 shadow-sm">
              <div className="flex items-center mb-2">
                <MapPinIcon className="w-8 h-8 text-purple-600 mr-3" />
                <div>
                  <p className="text-sm text-gray-600">Permissions totales</p>
                  <p className="text-2xl font-bold text-gray-900">
                    {user.sites.reduce((acc, site) => acc + site.permissions.length, 0)}
                  </p>
                </div>
              </div>
            </div>

            <div className="bg-white rounded-xl p-6 shadow-sm">
              <div className="flex items-center mb-2">
                <ClockIcon className="w-8 h-8 text-signal-teal mr-3" />
                <div>
                  <p className="text-sm text-gray-600">Dernière modification</p>
                  <p className="text-lg font-bold text-gray-900">
                    {new Date(user.sites[0]?.assigned_at || Date.now()).toLocaleDateString('fr-FR')}
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Table des rôles par site */}
          <div className="bg-white rounded-xl shadow-sm overflow-hidden">
            <div className="px-6 py-4 border-b border-gray-200">
              <h2 className="text-lg font-medium text-gray-900">Rôles et permissions par site</h2>
            </div>
            
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Site
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Rôle
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Permissions
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Statut
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Assigné le
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {user.sites.map((site) => (
                    <tr key={site.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="flex items-center">
                          <BuildingOfficeIcon className="h-8 w-8 text-gray-400 mr-3" />
                          <div>
                            <div className="text-sm font-medium text-gray-900">{site.name}</div>
                            <div className="text-sm text-gray-500">{site.code}</div>
                          </div>
                        </div>
                      </td>
                      
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                          {site.role}
                        </span>
                      </td>
                      
                      <td className="px-6 py-4">
                        <div className="flex flex-wrap gap-1">
                          {site.permissions.map((permission, index) => (
                            <span
                              key={`${site.id}-${permission}-${index}`}
                              className={`inline-flex items-center px-2 py-1 rounded text-xs font-medium ${getPermissionColor(permission)}`}
                            >
                              {permission}
                            </span>
                          ))}
                        </div>
                      </td>
                      
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                          site.is_active
                            ? 'bg-green-100 text-green-800 border border-green-200'
                            : 'bg-red-100 text-red-800 border border-red-200'
                        }`}>
                          {site.is_active ? (
                            <>
                              <CheckCircleIcon className="h-3 w-3 mr-1" />
                              Actif
                            </>
                          ) : (
                            <>
                              <XCircleIcon className="h-3 w-3 mr-1" />
                              Inactif
                            </>
                          )}
                        </span>
                      </td>
                      
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {new Date(site.assigned_at).toLocaleDateString('fr-FR')}
                      </td>
                      
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                        <div className="flex space-x-2">
                          <button
                            onClick={() => {
                              setSelectedSite(site);
                              setSelectedRole(site.role);
                              setShowEditRoleDialog(true);
                            }}
                            className="text-blue-600 hover:text-blue-900 hover:bg-blue-50 p-1 rounded transition-colors"
                            title="Modifier le rôle"
                          >
                            <PencilIcon className="h-4 w-4" />
                          </button>
                          <button
                            onClick={() => handleRemoveRole(site.id)}
                            className="text-red-600 hover:text-red-900 hover:bg-red-50 p-1 rounded transition-colors"
                            title="Retirer le rôle"
                          >
                            <TrashIcon className="h-4 w-4" />
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>

      {/* Modal d'ajout de rôle */}
      <Dialog
        isOpen={showAddRoleDialog}
        onClose={() => setShowAddRoleDialog(false)}
        title="Assigner un rôle"
        size="md"
      >
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Site *
            </label>
            <select
              value={selectedSite?.id || ''}
              onChange={(e) => {
                const site = user.sites.find(s => s.id === e.target.value);
                setSelectedSite(site);
              }}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-signal-teal focus:border-signal-teal"
              required
            >
              <option value="">Sélectionner un site</option>
              {user.sites.map(site => (
                <option key={site.id} value={site.id}>
                  {site.name} ({site.code})
                </option>
              ))}
            </select>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Rôle *
            </label>
            <select
              value={selectedRole}
              onChange={(e) => setSelectedRole(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-signal-teal focus:border-signal-teal"
              required
            >
              <option value="">Sélectionner un rôle</option>
              {user.available_roles.map(role => (
                <option key={role.id} value={role.key}>
                  {role.label} - {role.description}
                </option>
              ))}
            </select>
          </div>

          <div className="flex gap-3 pt-4">
            <button
              type="button"
              onClick={() => setShowAddRoleDialog(false)}
              className="flex-1 rounded-xl px-4 py-2 text-sm font-medium text-gray-700 bg-gray-200 hover:bg-gray-300 transition-colors"
            >
              Annuler
            </button>
            <button
              onClick={handleAddRole}
              disabled={!selectedSite || !selectedRole}
              className="flex-1 rounded-xl px-4 py-2 text-sm font-medium text-white bg-signal-teal hover:bg-signal-teal-dark disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
            >
              Assigner le rôle
            </button>
          </div>
        </div>
      </Dialog>

      {/* Modal de modification de rôle */}
      <Dialog
        isOpen={showEditRoleDialog}
        onClose={() => setShowEditRoleDialog(false)}
        title="Modifier le rôle"
        size="md"
      >
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Site
            </label>
            <p className="text-sm text-gray-900 bg-gray-50 px-3 py-2 rounded-lg">
              {selectedSite?.name} ({selectedSite?.code})
            </p>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Nouveau rôle *
            </label>
            <select
              value={selectedRole}
              onChange={(e) => setSelectedRole(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-signal-teal focus:border-signal-teal"
              required
            >
              <option value="">Sélectionner un rôle</option>
              {user.available_roles.map(role => (
                <option key={role.id} value={role.key}>
                  {role.label} - {role.description}
                </option>
              ))}
            </select>
          </div>

          <div className="flex gap-3 pt-4">
            <button
              type="button"
              onClick={() => setShowEditRoleDialog(false)}
              className="flex-1 rounded-xl px-4 py-2 text-sm font-medium text-gray-700 bg-gray-200 hover:bg-gray-300 transition-colors"
            >
              Annuler
            </button>
            <button
              onClick={handleEditRole}
              disabled={!selectedRole}
              className="flex-1 rounded-xl px-4 py-2 text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
            >
              Modifier le rôle
            </button>
          </div>
        </div>
      </Dialog>

      {/* Container des toasts */}
      <ToastContainer toasts={toasts} position="top-right" />
    </div>
  );
};

export default UserRoles;
