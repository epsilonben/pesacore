import React, { useState, useEffect } from 'react';
import { PlusIcon, PencilIcon, TrashIcon, EyeIcon, UserIcon, ChevronLeftIcon, ChevronRightIcon, TruckIcon } from '@heroicons/react/24/outline';
import weighingService from '../../services/weighing';
import { Chauffeur } from '../../types';
import { AddDriverModal, EditDriverModal, DriverDetailsModal, DeleteDriverModal, DriverVehiclesModal } from '../modals';

const DriverManagement: React.FC = () => {
  const [drivers, setDrivers] = useState<Chauffeur[]>([]);
  const [loading, setLoading] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedDriver, setSelectedDriver] = useState<Chauffeur | null>(null);
  
  // États pour la pagination
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalCount, setTotalCount] = useState(0);
  const pageSize = 10;
  
  // États des modales
  const [isAddModalOpen, setIsAddModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);
  const [isDetailsModalOpen, setIsDetailsModalOpen] = useState(false);
  const [isVehiclesModalOpen, setIsVehiclesModalOpen] = useState(false);

  useEffect(() => {
    loadDrivers();
  }, [currentPage, searchTerm]);

  const loadDrivers = async () => {
    setLoading(true);
    try {
      const params = {
        page: currentPage,
        page_size: pageSize,
        ordering: 'nom,prenom', // Tri alphabétique par nom puis prénom
        search: searchTerm || undefined
      };
      
      const response = await weighingService.getChauffeurs(params);
      
      if (response && response.results) {
        setDrivers(response.results || []);
        setTotalCount(response.count || 0);
        setTotalPages(Math.ceil((response.count || 0) / pageSize));
      }
    } catch (error) {
      console.error('Erreur lors du chargement des chauffeurs:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleAddDriver = async (driverData: any) => {
    try {
      await weighingService.createChauffeur(driverData);
      await loadDrivers();
      setIsAddModalOpen(false);
      
      // Afficher un message de succès
      alert('Chauffeur ajouté avec succès !');
    } catch (error) {
      console.error('Erreur lors de l\'ajout du chauffeur:', error);
      alert('Erreur lors de l\'ajout du chauffeur');
    }
  };

  const handleVehicleDetached = async () => {
    // Rafraîchir seulement le chauffeur sélectionné au lieu de tous les chauffeurs
    if (selectedDriver) {
      try {
        const updatedDriver = await weighingService.getChauffeur(selectedDriver.id);
        setDrivers(prev => prev.map(driver => 
          driver.id === selectedDriver.id ? updatedDriver : driver
        ));
        setSelectedDriver(updatedDriver);
      } catch (error) {
        console.error('Erreur lors du rafraîchissement du chauffeur:', error);
        // Fallback: recharger tous les chauffeurs
        await loadDrivers();
      }
    }
  };

  const handleEditDriver = async (driverData: Partial<any>) => {
    if (!selectedDriver) return;
    
    try {
      await weighingService.updateChauffeur(selectedDriver.id, driverData);
      await loadDrivers();
      setIsEditModalOpen(false);
      setSelectedDriver(null);
      
      // Afficher un message de succès
      alert('Chauffeur modifié avec succès !');
    } catch (error) {
      console.error('Erreur lors de la modification du chauffeur:', error);
      alert('Erreur lors de la modification du chauffeur');
    }
  };

  const handleDeleteDriver = async () => {
    if (!selectedDriver) return;
    
    try {
      await weighingService.deleteChauffeur(selectedDriver.id);
      await loadDrivers();
      setIsDeleteModalOpen(false);
      setSelectedDriver(null);
      
      // Afficher un message de succès
      alert('Chauffeur supprimé avec succès !');
    } catch (error) {
      console.error('Erreur lors de la suppression du chauffeur:', error);
      alert('Erreur lors de la suppression du chauffeur');
    }
  };

  // Fonctions de pagination
  const handlePageChange = (page: number) => {
    setCurrentPage(page);
  };

  const handleSearchChange = (value: string) => {
    setSearchTerm(value);
    setCurrentPage(1); // Reset à la première page lors de la recherche
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center p-8">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-signal-teal"></div>
        <span className="ml-2 text-gray-600">Chargement...</span>
      </div>
    );
  }
  
  return (
    <div className="space-y-6">
      {/* Header avec recherche et bouton d'ajout */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between space-y-4 sm:space-y-0">
        <div className="flex-1 max-w-md">
          <div className="relative">
            <input
              type="text"
              placeholder="Rechercher un chauffeur..."
              value={searchTerm}
              onChange={(e) => handleSearchChange(e.target.value)}
              className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-signal-teal focus:border-transparent"
            />
            <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
              <svg className="h-5 w-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
            </div>
          </div>
        </div>
        
        <button
          onClick={() => setIsAddModalOpen(true)}
          className="inline-flex items-center px-4 py-2 bg-signal-teal text-white text-sm font-medium rounded-lg hover:bg-signal-teal-dark focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-signal-teal transition-colors"
        >
          <PlusIcon className="h-5 w-5 mr-2" />
          Ajouter un chauffeur
        </button>
      </div>

      {/* Statistiques */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-gradient-to-r from-blue-500 to-blue-600 rounded-lg p-6 text-white">
          <div className="flex items-center">
            <div className="p-2 bg-blue-400 rounded-lg">
              <UserIcon className="h-6 w-6" />
            </div>
            <div className="ml-4">
              <p className="text-blue-100 text-sm font-medium">Total Chauffeurs</p>
              <p className="text-2xl font-bold">{drivers.length}</p>
            </div>
          </div>
        </div>
        
        <div className="bg-gradient-to-r from-green-500 to-green-600 rounded-lg p-6 text-white">
          <div className="flex items-center">
            <div className="p-2 bg-green-400 rounded-lg">
              <UserIcon className="h-6 w-6" />
            </div>
            <div className="ml-4">
              <p className="text-green-100 text-sm font-medium">Total Livraisons</p>
              <p className="text-2xl font-bold">{drivers.reduce((sum, driver) => sum + (driver.nombre_livraisons || 0), 0)}</p>
            </div>
          </div>
        </div>
        
        <div className="bg-gradient-to-r from-purple-500 to-purple-600 rounded-lg p-6 text-white">
          <div className="flex items-center">
            <div className="p-2 bg-purple-400 rounded-lg">
              <UserIcon className="h-6 w-6" />
            </div>
            <div className="ml-4">
              <p className="text-purple-100 text-sm font-medium">Moyenne Livraisons</p>
              <p className="text-2xl font-bold">
                {drivers.length > 0 ? Math.round(drivers.reduce((sum, driver) => sum + (driver.nombre_livraisons || 0), 0) / drivers.length) : 0}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Table des chauffeurs */}
      <div className="bg-white rounded-lg shadow overflow-hidden">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Nom Complet
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Permis
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Téléphone
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Email
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Véhicules
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Livraisons
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {drivers.map((driver) => (
                <tr key={driver.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm font-medium text-gray-900">
                      {driver.prenom} {driver.nom}
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm text-gray-900">{driver.permis}</div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm text-gray-900">{driver.telephone || 'Non renseigné'}</div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm text-gray-900">{driver.email || 'Non renseigné'}</div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="flex items-center space-x-2">
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                        {driver.camions_count || driver.camions?.length || driver.camions_info?.length || 0} véhicule{(driver.camions_count || driver.camions?.length || driver.camions_info?.length || 0) > 1 ? 's' : ''}
                      </span>
                      {(driver.camions_count || driver.camions?.length || driver.camions_info?.length || 0) > 0 && (
                        <button
                          onClick={() => {
                            setSelectedDriver(driver);
                            setIsVehiclesModalOpen(true);
                          }}
                          className="text-blue-600 hover:text-blue-900 p-1 rounded"
                          title="Voir les véhicules"
                        >
                          <TruckIcon className="h-4 w-4" />
                        </button>
                      )}
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm text-gray-900">{driver.nombre_livraisons || 0}</div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                    <div className="flex items-center space-x-2">
                      <button
                        onClick={() => {
                          setSelectedDriver(driver);
                          setIsDetailsModalOpen(true);
                        }}
                        className="text-blue-600 hover:text-blue-900 p-1 rounded"
                        title="Voir les détails"
                      >
                        <EyeIcon className="h-4 w-4" />
                      </button>
                      <button
                        onClick={() => {
                          setSelectedDriver(driver);
                          setIsEditModalOpen(true);
                        }}
                        className="text-signal-teal hover:text-signal-teal-dark p-1 rounded"
                        title="Modifier"
                      >
                        <PencilIcon className="h-4 w-4" />
                      </button>
                      <button
                        onClick={() => {
                          setSelectedDriver(driver);
                          setIsDeleteModalOpen(true);
                        }}
                        className="text-red-600 hover:text-red-900 p-1 rounded"
                        title="Supprimer"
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
        
        {drivers.length === 0 && (
          <div className="text-center py-12">
            <UserIcon className="mx-auto h-12 w-12 text-gray-400" />
            <h3 className="mt-2 text-sm font-medium text-gray-900">Aucun chauffeur</h3>
            <p className="mt-1 text-sm text-gray-500">
              {searchTerm ? 'Aucun chauffeur ne correspond à votre recherche.' : 'Commencez par ajouter votre premier chauffeur.'}
            </p>
            {!searchTerm && (
              <div className="mt-6">
                <button
                  onClick={() => setIsAddModalOpen(true)}
                  className="inline-flex items-center px-4 py-2 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-signal-teal hover:bg-signal-teal-dark focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-signal-teal"
                >
                  <PlusIcon className="h-5 w-5 mr-2" />
                  Ajouter un chauffeur
                </button>
              </div>
            )}
          </div>
        )}
        
        {/* Contrôles de pagination */}
        {totalPages > 1 && (
          <div className="bg-white px-4 py-3 flex items-center justify-between border-t border-gray-200 sm:px-6">
            <div className="flex-1 flex justify-between sm:hidden">
              <button
                onClick={() => handlePageChange(currentPage - 1)}
                disabled={currentPage === 1}
                className="relative inline-flex items-center px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                Précédent
              </button>
              <button
                onClick={() => handlePageChange(currentPage + 1)}
                disabled={currentPage === totalPages}
                className="ml-3 relative inline-flex items-center px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                Suivant
              </button>
            </div>
            <div className="hidden sm:flex-1 sm:flex sm:items-center sm:justify-between">
              <div>
                <p className="text-sm text-gray-700">
                  Affichage de <span className="font-medium">{(currentPage - 1) * pageSize + 1}</span> à <span className="font-medium">
                    {Math.min(currentPage * pageSize, totalCount)}
                  </span> sur <span className="font-medium">{totalCount}</span> résultats
                </p>
              </div>
              <div>
                <nav className="relative z-0 inline-flex rounded-md shadow-sm -space-x-px" aria-label="Pagination">
                  <button
                    onClick={() => handlePageChange(currentPage - 1)}
                    disabled={currentPage === 1}
                    className="relative inline-flex items-center px-2 py-2 rounded-l-md border border-gray-300 bg-white text-sm font-medium text-gray-500 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    <ChevronLeftIcon className="h-5 w-5" />
                  </button>
                  
                  {/* Numéros de page */}
                  {Array.from({ length: Math.min(5, totalPages) }, (_, i) => {
                    let pageNum;
                    if (totalPages <= 5) {
                      pageNum = i + 1;
                    } else if (currentPage <= 3) {
                      pageNum = i + 1;
                    } else if (currentPage >= totalPages - 2) {
                      pageNum = totalPages - 4 + i;
                    } else {
                      pageNum = currentPage - 2 + i;
                    }
                    
                    return (
                      <button
                        key={pageNum}
                        onClick={() => handlePageChange(pageNum)}
                        className={`relative inline-flex items-center px-4 py-2 border text-sm font-medium ${
                          pageNum === currentPage
                            ? 'z-10 bg-teal-50 border-signal-teal text-signal-teal'
                            : 'bg-white border-gray-300 text-gray-500 hover:bg-gray-50'
                        }`}
                      >
                        {pageNum}
                      </button>
                    );
                  })}
                  
                  <button
                    onClick={() => handlePageChange(currentPage + 1)}
                    disabled={currentPage === totalPages}
                    className="relative inline-flex items-center px-2 py-2 rounded-r-md border border-gray-300 bg-white text-sm font-medium text-gray-500 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    <ChevronRightIcon className="h-5 w-5" />
                  </button>
                </nav>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Modales */}
      <AddDriverModal
        isOpen={isAddModalOpen}
        onClose={() => setIsAddModalOpen(false)}
        onSave={handleAddDriver}
      />

      {/* Modales pour l'édition, suppression et détails */}
      {selectedDriver && (
        <>
          <EditDriverModal
            isOpen={isEditModalOpen}
            onClose={() => {
              setIsEditModalOpen(false);
              setSelectedDriver(null);
            }}
            onSave={handleEditDriver}
            driver={selectedDriver}
          />

          <DriverDetailsModal
            isOpen={isDetailsModalOpen}
            onClose={() => {
              setIsDetailsModalOpen(false);
              setSelectedDriver(null);
            }}
            driver={selectedDriver}
          />

          <DeleteDriverModal
            isOpen={isDeleteModalOpen}
            onClose={() => {
              setIsDeleteModalOpen(false);
              setSelectedDriver(null);
            }}
            onConfirm={handleDeleteDriver}
            driver={selectedDriver}
          />

          <DriverVehiclesModal
            isOpen={isVehiclesModalOpen}
            onClose={() => {
              setIsVehiclesModalOpen(false);
              setSelectedDriver(null);
            }}
            driver={selectedDriver}
            onVehicleDetached={handleVehicleDetached}
          />
        </>
      )}
    </div>
  );
};

export default DriverManagement;
