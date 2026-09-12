/**
 * Composant de gestion des rôles et permissions
 */
import React, { useState, useEffect } from 'react';
import { permissionService, Permission, Role } from '../../services/permissions';

interface RoleManagementProps {
  userId?: number;
}

export const RoleManagement: React.FC<RoleManagementProps> = ({ userId }) => {
  const [roles, setRoles] = useState<Role[]>([]);
  const [permissions, setPermissions] = useState<Permission[]>([]);
  const [userRoles, setUserRoles] = useState<Role[]>([]);
  const [userPermissions, setUserPermissions] = useState<Permission[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedRole, setSelectedRole] = useState<Role | null>(null);
  const [showRoleModal, setShowRoleModal] = useState(false);

  useEffect(() => {
    loadData();
  }, [userId]);

  const loadData = async () => {
    setLoading(true);
    try {
      const [rolesData, permissionsData] = await Promise.all([
        permissionService.getAllRoles(),
        permissionService.getAllPermissions()
      ]);
      
      setRoles(rolesData);
      setPermissions(permissionsData);
      
      if (userId) {
        const [userRolesData, userPermissionsData] = await Promise.all([
          permissionService.getUserRoles(userId),
          permissionService.getUserPermissionsById(userId)
        ]);
        
        setUserRoles(userRolesData);
        setUserPermissions(userPermissionsData);
      }
    } catch (error) {
      console.error('Erreur lors du chargement des données:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleAssignRole = async (roleId: number) => {
    if (!userId) return;
    
    try {
      const success = await permissionService.assignRoleToUser(userId, roleId);
      if (success) {
        await loadData();
        alert('Rôle assigné avec succès');
      }
    } catch (error) {
      console.error('Erreur lors de l\'assignation du rôle:', error);
      alert('Erreur lors de l\'assignation du rôle');
    }
  };

  const handleRemoveRole = async (userRoleId: number) => {
    try {
      const success = await permissionService.removeRoleFromUser(userRoleId);
      if (success) {
        await loadData();
        alert('Rôle retiré avec succès');
      }
    } catch (error) {
      console.error('Erreur lors de la suppression du rôle:', error);
      alert('Erreur lors de la suppression du rôle');
    }
  };

  const handleAssignPermission = async (permissionId: number, accessLevel: string = 'READ') => {
    if (!selectedRole) return;
    
    try {
      const success = await permissionService.assignPermissionToRole(selectedRole.id, permissionId, accessLevel);
      if (success) {
        await loadData();
        alert('Permission assignée avec succès');
      }
    } catch (error) {
      console.error('Erreur lors de l\'assignation de la permission:', error);
      alert('Erreur lors de l\'assignation de la permission');
    }
  };

  const handleRemovePermission = async (permissionId: number) => {
    if (!selectedRole) return;
    
    try {
      const success = await permissionService.removePermissionFromRole(selectedRole.id, permissionId);
      if (success) {
        await loadData();
        alert('Permission retirée avec succès');
      }
    } catch (error) {
      console.error('Erreur lors de la suppression de la permission:', error);
      alert('Erreur lors de la suppression de la permission');
    }
  };

  const getPermissionsByCategory = () => {
    const categories: Record<string, Permission[]> = {};
    permissions.forEach(permission => {
      if (!categories[permission.category]) {
        categories[permission.category] = [];
      }
      categories[permission.category].push(permission);
    });
    return categories;
  };


  if (loading) {
    return <div className="loading">Chargement...</div>;
  }

  return (
    <div className="role-management">
      <div className="row">
        {/* Liste des rôles */}
        <div className="col-md-4">
          <div className="card">
            <div className="card-header">
              <h5>Rôles disponibles</h5>
            </div>
            <div className="card-body">
              <div className="list-group">
                {roles.map(role => (
                  <div key={role.id} className="list-group-item">
                    <div className="d-flex justify-content-between align-items-center">
                      <div>
                        <h6 className="mb-1">{role.display_name}</h6>
                        <p className="mb-1 text-muted">{role.description}</p>
                        <small className="text-muted">
                          {role.permissions_count} permissions • {role.users_count} utilisateurs
                        </small>
                      </div>
                      <div className="btn-group">
                        <button
                          className="btn btn-sm btn-outline-primary"
                          onClick={() => {
                            setSelectedRole(role);
                            setShowRoleModal(true);
                          }}
                        >
                          Gérer
                        </button>
                        {userId && (
                          <button
                            className="btn btn-sm btn-success"
                            onClick={() => handleAssignRole(role.id)}
                            disabled={userRoles.some(ur => ur.id === role.id)}
                          >
                            Assigner
                          </button>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Rôles de l'utilisateur */}
        {userId && (
          <div className="col-md-4">
            <div className="card">
              <div className="card-header">
                <h5>Rôles de l'utilisateur</h5>
              </div>
              <div className="card-body">
                {userRoles.length === 0 ? (
                  <p className="text-muted">Aucun rôle assigné</p>
                ) : (
                  <div className="list-group">
                    {userRoles.map(role => (
                      <div key={role.id} className="list-group-item">
                        <div className="d-flex justify-content-between align-items-center">
                          <div>
                            <h6 className="mb-1">{role.display_name}</h6>
                            <p className="mb-1 text-muted">{role.description}</p>
                          </div>
                          <button
                            className="btn btn-sm btn-danger"
                            onClick={() => handleRemoveRole(role.id)}
                          >
                            Retirer
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {/* Permissions de l'utilisateur */}
        {userId && (
          <div className="col-md-4">
            <div className="card">
              <div className="card-header">
                <h5>Permissions de l'utilisateur</h5>
              </div>
              <div className="card-body">
                {userPermissions.length === 0 ? (
                  <p className="text-muted">Aucune permission</p>
                ) : (
                  <div className="permissions-list">
                    {Object.entries(getPermissionsByCategory()).map(([category, categoryPermissions]) => (
                      <div key={category} className="mb-3">
                        <h6 className="text-primary">{category}</h6>
                        <div className="list-group list-group-flush">
                          {categoryPermissions
                            .filter(p => userPermissions.some(up => up.id === p.id))
                            .map(permission => (
                              <div key={permission.id} className="list-group-item py-2">
                                <div className="d-flex justify-content-between align-items-center">
                                  <div>
                                    <span className="fw-bold">{permission.name}</span>
                                    <br />
                                    <small className="text-muted">{permission.description}</small>
                                  </div>
                                  <span className={`badge bg-${permission.access_level === 'ADMIN' ? 'danger' : permission.access_level === 'WRITE' ? 'warning' : 'success'}`}>
                                    {permission.access_level}
                                  </span>
                                </div>
                              </div>
                            ))}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Modal de gestion des permissions d'un rôle */}
      {showRoleModal && selectedRole && (
        <div className="modal show d-block" style={{ backgroundColor: 'rgba(0,0,0,0.5)' }}>
          <div className="modal-dialog modal-lg">
            <div className="modal-content">
              <div className="modal-header">
                <h5 className="modal-title">
                  Gérer les permissions - {selectedRole.display_name}
                </h5>
                <button
                  type="button"
                  className="btn-close"
                  onClick={() => setShowRoleModal(false)}
                ></button>
              </div>
              <div className="modal-body">
                <div className="permissions-grid">
                  {Object.entries(getPermissionsByCategory()).map(([category, categoryPermissions]) => (
                    <div key={category} className="mb-4">
                      <h6 className="text-primary">{category}</h6>
                      <div className="row">
                        {categoryPermissions.map(permission => (
                          <div key={permission.id} className="col-md-6 mb-2">
                            <div className="card">
                              <div className="card-body p-2">
                                <div className="d-flex justify-content-between align-items-center">
                                  <div>
                                    <span className="fw-bold">{permission.name}</span>
                                    <br />
                                    <small className="text-muted">{permission.description}</small>
                                  </div>
                                  <div className="btn-group">
                                    <select
                                      className="form-select form-select-sm"
                                      onChange={(e) => {
                                        if (e.target.value) {
                                          handleAssignPermission(permission.id, e.target.value);
                                        }
                                      }}
                                    >
                                      <option value="">Niveau</option>
                                      <option value="READ">Lecture</option>
                                      <option value="WRITE">Écriture</option>
                                      <option value="DELETE">Suppression</option>
                                      <option value="ADMIN">Administration</option>
                                    </select>
                                    <button
                                      className="btn btn-sm btn-outline-danger"
                                      onClick={() => handleRemovePermission(permission.id)}
                                    >
                                      Retirer
                                    </button>
                                  </div>
                                </div>
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
              <div className="modal-footer">
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => setShowRoleModal(false)}
                >
                  Fermer
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default RoleManagement;
