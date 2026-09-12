import React, { useState, useEffect } from 'react';
import { PlusIcon, TruckIcon } from '@heroicons/react/24/outline';
import TrailersTable from '../components/tables/TrailersTable';
import AddTrailerModal from '../components/modals/AddTrailerModal';
import EditTrailerModal from '../components/modals/EditTrailerModal';
import DeleteTrailerModal from '../components/modals/DeleteTrailerModal';
import TrailerDetailsModal from '../components/modals/TrailerDetailsModal';
import { Trailer, TrailerFormData, TrailerStats } from '../types';

const TrailersPage: React.FC = () => {
  // États des modals
  const [isAddModalOpen, setIsAddModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);
  const [isDetailsModalOpen, setIsDetailsModalOpen] = useState(false);

  // États des données
  const [trailers, setTrailers] = useState<Trailer[]>([]);
  const [selectedTrailer, setSelectedTrailer] = useState<Trailer | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Charger les données au montage du composant
  useEffect(() => {
    loadTrailers();
  }, []);

  // Simuler le chargement des données depuis une API
  const loadTrailers = async () => {
    setIsLoading(true);
    try {
      // Simulation d'un appel API
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      // Données de démonstration
      const mockTrailers: Trailer[] = [
        {
          id: '1',
          numero: 'REM-001',
          type: 'plateau',
          capacite: 20000,
          longueur: 6.0,
          largeur: 2.5,
          hauteur: 2.8,
          proprietaire: 'Transport Dubois',
          statut: 'actif',
          dateCreation: '2024-01-15T10:00:00Z',
          dateModification: '2024-01-15T10:00:00Z',
          notes: 'Remorque en excellent état'
        },
        {
          id: '2',
          numero: 'REM-002',
          type: 'benne',
          capacite: 15000,
          longueur: 5.5,
          largeur: 2.4,
          hauteur: 2.2,
          proprietaire: 'Entreprise Martin',
          statut: 'maintenance',
          dateCreation: '2024-01-10T14:30:00Z',
          dateModification: '2024-01-20T09:15:00Z',
          notes: 'Maintenance préventive programmée'
        },
        {
          id: '3',
          numero: 'REM-003',
          type: 'citerne',
          capacite: 25000,
          longueur: 7.0,
          largeur: 2.6,
          hauteur: 3.0,
          proprietaire: 'Transport Dubois',
          statut: 'actif',
          dateCreation: '2024-01-05T08:45:00Z',
          dateModification: '2024-01-05T08:45:00Z'
        },
        {
          id: '4',
          numero: 'REM-004',
          type: 'frigorifique',
          capacite: 18000,
          longueur: 6.5,
          largeur: 2.5,
          hauteur: 2.9,
          proprietaire: 'Logistique Express',
          statut: 'hors-service',
          dateCreation: '2023-12-20T16:20:00Z',
          dateModification: '2024-01-18T11:30:00Z',
          notes: 'Panne du système de refroidissement'
        },
        {
          id: '5',
          numero: 'REM-005',
          type: 'couvert',
          capacite: 12000,
          longueur: 5.0,
          largeur: 2.3,
          hauteur: 2.7,
          proprietaire: 'Transport Dubois',
          statut: 'actif',
          dateCreation: '2024-01-12T13:15:00Z',
          dateModification: '2024-01-12T13:15:00Z'
        }
      ];

      setTrailers(mockTrailers);
    } catch (error) {
      console.error('Erreur lors du chargement des remorques:', error);
    } finally {
      setIsLoading(false);
    }
  };

  // Gestionnaires d'événements
  const handleAddTrailer = (trailer: any) => {
    const newTrailer: Trailer = {
      ...trailer,
      type: trailer.type as Trailer['type'],
      id: Date.now().toString(),
      dateCreation: new Date().toISOString(),
      dateModification: new Date().toISOString()
    };

    setTrailers(prev => [newTrailer, ...prev]);
    setIsAddModalOpen(false);
  };

  const handleEditTrailer = (trailer: Trailer) => {
    setSelectedTrailer(trailer);
    setIsEditModalOpen(true);
  };

  const handleUpdateTrailer = (trailerData: Partial<TrailerFormData>) => {
    if (selectedTrailer) {
      const updatedTrailer: Trailer = {
        ...selectedTrailer,
        ...trailerData,
        type: trailerData.type as Trailer['type'] || selectedTrailer.type,
        statut: trailerData.statut as Trailer['statut'] || selectedTrailer.statut,
        dateModification: new Date().toISOString()
      };
      
      setTrailers(prev => prev.map(trailer => 
        trailer.id === selectedTrailer.id ? updatedTrailer : trailer
      ));
      setIsEditModalOpen(false);
      setSelectedTrailer(null);
    }
  };

  const handleDeleteTrailer = (trailer: Trailer) => {
    setSelectedTrailer(trailer);
    setIsDeleteModalOpen(true);
  };

  const handleConfirmDelete = () => {
    if (selectedTrailer) {
      setTrailers(prev => prev.filter(trailer => trailer.id !== selectedTrailer.id));
      setIsDeleteModalOpen(false);
      setSelectedTrailer(null);
    }
  };

  const handleViewDetails = (trailer: Trailer) => {
    setSelectedTrailer(trailer);
    setIsDetailsModalOpen(true);
  };


  // Calculs pour les statistiques
  const stats: TrailerStats = {
    total: trailers.length,
    actif: trailers.filter(t => t.statut === 'actif').length,
    maintenance: trailers.filter(t => t.statut === 'maintenance').length,
    horsService: trailers.filter(t => t.statut === 'hors-service').length
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-signal-teal mx-auto mb-4"></div>
          <p className="text-gray-600">Chargement des remorques...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* En-tête de la page */}
        <div className="mb-8">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900 flex items-center">
                <TruckIcon className="h-8 w-8 text-signal-teal mr-3" />
                Gestion des Remorques
              </h1>
              <p className="mt-2 text-gray-600">
                Gérez votre flotte de remorques, leurs caractéristiques et leur statut
              </p>
            </div>
            <button
              onClick={() => setIsAddModalOpen(true)}
              className="inline-flex items-center px-4 py-2 bg-signal-teal text-white rounded-lg hover:bg-signal-teal-dark transition-colors"
            >
              <PlusIcon className="h-5 w-5 mr-2" />
              Ajouter une remorque
            </button>
          </div>
        </div>

        {/* Statistiques */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <TruckIcon className="h-8 w-8 text-blue-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">Total</p>
                <p className="text-2xl font-semibold text-gray-900">{stats.total}</p>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className="h-8 w-8 bg-green-100 rounded-full flex items-center justify-center">
                  <div className="h-3 w-3 bg-green-600 rounded-full"></div>
                </div>
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">Actives</p>
                <p className="text-2xl font-semibold text-green-600">{stats.actif}</p>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className="h-8 w-8 bg-yellow-100 rounded-full flex items-center justify-center">
                  <div className="h-3 w-3 bg-yellow-600 rounded-full"></div>
                </div>
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">En maintenance</p>
                <p className="text-2xl font-semibold text-yellow-600">{stats.maintenance}</p>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className="h-8 w-8 bg-red-100 rounded-full flex items-center justify-center">
                  <div className="h-3 w-3 bg-red-600 rounded-full"></div>
                </div>
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">Hors service</p>
                <p className="text-2xl font-semibold text-red-600">{stats.horsService}</p>
              </div>
            </div>
          </div>
        </div>

        {/* Tableau des remorques */}
        <div className="bg-white rounded-lg shadow">
          <TrailersTable
            trailers={trailers}
            onEdit={handleEditTrailer}
            onDelete={handleDeleteTrailer}
            onViewDetails={handleViewDetails}
          />
        </div>
      </div>

      {/* Modals */}
      <AddTrailerModal
        isOpen={isAddModalOpen}
        onClose={() => setIsAddModalOpen(false)}
        onSave={handleAddTrailer}
      />

      {selectedTrailer && (
        <EditTrailerModal
          isOpen={isEditModalOpen}
          onClose={() => {
            setIsEditModalOpen(false);
            setSelectedTrailer(null);
          }}
          onSave={handleUpdateTrailer as any}
          trailer={selectedTrailer as any}
        />
      )}

      {selectedTrailer && (
        <DeleteTrailerModal
          isOpen={isDeleteModalOpen}
          onClose={() => {
            setIsDeleteModalOpen(false);
            setSelectedTrailer(null);
          }}
          onConfirm={handleConfirmDelete}
          trailer={selectedTrailer as any}
        />
      )}

      {selectedTrailer && (
        <TrailerDetailsModal
          isOpen={isDetailsModalOpen}
          onClose={() => {
            setIsDetailsModalOpen(false);
            setSelectedTrailer(null);
          }}
          trailer={selectedTrailer as any}
        />
      )}
    </div>
  );
};

export default TrailersPage;
