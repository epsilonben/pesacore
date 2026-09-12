import React, { useState } from 'react';
import { usePermissions } from '@/hooks/usePermissions';
import { XMarkIcon } from '@heroicons/react/24/outline';

const PermissionDetails: React.FC = () => {
  const { permissions, permissionCodes, roles, loading, error } = usePermissions();
  const [isOpen, setIsOpen] = useState(false);

  if (loading) {
    return (
      <button 
        onClick={() => setIsOpen(true)}
        className="text-xs text-gray-500 hover:text-blue-500"
        disabled
      >
        🔑 Chargement...
      </button>
    );
  }

  if (error) {
    return (
      <button 
        onClick={() => setIsOpen(true)}
        className="text-xs text-red-500 hover:text-red-700"
      >
        🔑 Erreur: {error}
      </button>
    );
  }

  return (
    <>
      <button 
        onClick={() => setIsOpen(true)}
        className="text-xs text-blue-500 hover:text-blue-700 underline"
      >
        🔑 {permissionCodes.length} permissions
      </button>

      {isOpen && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-4xl max-h-[80vh] overflow-y-auto">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-lg font-semibold">Détails des Permissions</h2>
              <button 
                onClick={() => setIsOpen(false)}
                className="text-gray-500 hover:text-gray-700"
              >
                <XMarkIcon className="h-6 w-6" />
              </button>
            </div>

            <div className="space-y-4">
              {/* Statistiques */}
              <div className="bg-gray-50 p-4 rounded-lg">
                <h3 className="font-medium mb-2">📊 Statistiques</h3>
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>Permissions: <span className="font-mono">{permissions.length}</span></div>
                  <div>Codes: <span className="font-mono">{permissionCodes.length}</span></div>
                  <div>Rôles: <span className="font-mono">{roles.length}</span></div>
                  <div>État: <span className="text-green-600">✅ Initialisé</span></div>
                </div>
              </div>

              {/* Rôles */}
              {roles.length > 0 && (
                <div className="bg-blue-50 p-4 rounded-lg">
                  <h3 className="font-medium mb-2">👥 Rôles</h3>
                  <div className="space-y-2">
                    {roles.map((role, index) => (
                      <div key={index} className="text-sm">
                        <span className="font-mono bg-blue-100 px-2 py-1 rounded">
                          {role.name}
                        </span>
                        <span className="ml-2 text-gray-600">{role.display_name}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Permissions par catégorie */}
              {permissions.length > 0 && (
                <div className="bg-green-50 p-4 rounded-lg">
                  <h3 className="font-medium mb-2">🔑 Permissions par catégorie</h3>
                  <div className="space-y-2">
                    {Object.entries(
                      permissions.reduce((acc, perm) => {
                        if (!acc[perm.category]) acc[perm.category] = [];
                        acc[perm.category].push(perm);
                        return acc;
                      }, {} as Record<string, any[]>)
                    ).map(([category, perms]) => (
                      <div key={category} className="text-sm">
                        <div className="font-medium text-gray-700">{category} ({perms.length})</div>
                        <div className="ml-4 space-y-1">
                          {perms.slice(0, 5).map((perm, idx) => (
                            <div key={idx} className="text-xs text-gray-600">
                              • {perm.code}: {perm.name}
                            </div>
                          ))}
                          {perms.length > 5 && (
                            <div className="text-xs text-gray-500">... et {perms.length - 5} autres</div>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Codes de permissions */}
              {permissionCodes.length > 0 && (
                <div className="bg-yellow-50 p-4 rounded-lg">
                  <h3 className="font-medium mb-2">📝 Codes de permissions</h3>
                  <div className="text-xs font-mono bg-white p-3 rounded border max-h-40 overflow-y-auto">
                    {permissionCodes.join(', ')}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </>
  );
};

export default PermissionDetails;
