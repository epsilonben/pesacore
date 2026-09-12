import React, { useState, useEffect, useCallback } from 'react';
import { 
  PlusIcon, 
  PencilIcon, 
  TrashIcon, 
  MagnifyingGlassIcon,
  CheckCircleIcon,
  XCircleIcon,
  ChevronLeftIcon,
  ChevronRightIcon
} from '@heroicons/react/24/outline';
import { Store, Warehouse, Building2, Package } from 'lucide-react';
import apiService from '../../services/api';

interface Store {
  id: number;
  nom: string;
  code: string;
  type_magasin?: string;
  type_magasin_display?: string;
  adresse?: string;
  ville?: string;
  region?: string;
  pays?: string;
  code_postal?: string;
  latitude?: number;
  longitude?: number;
  capacite_maximale?: number;
  surface?: number;
  hauteur?: number;
  equipements?: string;
  installations?: string;
  responsable_nom?: string;
  responsable_telephone?: string;
  responsable_email?: string;
  statut?: string;
  statut_display?: string;
  est_operational?: boolean;
  horaires_ouverture?: string;
  site?: number;
  notes?: string;
  created_at?: string;
  updated_at?: string;
}

interface StoreFormData {
  nom: string;
  code: string;
  type_magasin?: string;
  adresse?: string;
  ville?: string;
  region?: string;
  pays?: string;
  code_postal?: string;
  latitude ?: number;
  longitude?: number;
  capacite_maximale?: number;
  surface?: number;
  hauteur?: number;
  equipements?: string;
  installations?: string;
  responsable_nom?: string;
  responsable_telephone?: string;
  responsable_email?: string;
  statut?: string;
  est_operational?: boolean;
  horaires_ouverture?: string;
  site?: number;
  notes?: string;
}

const StoreManagement: React.FC = () => {
  const [stores, setStores] = useState<Store[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showModal, setShowModal] = useState(false);
  const [editingStore, setEditingStore] = useState<Store | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterType, setFilterType] = useState('');
  const [filterStatus, setFilterStatus] = useState('');
  
  // États pour la pagination
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalCount, setTotalCount] = useState(0);
  const pageSize = 10;

  const [formData, setFormData] = useState<StoreFormData>({
    nom: '',
    code: '',
    type_magasin: 'MAGASIN',
    adresse: '',
    ville: '',
    region: '',
    pays: 'Côte d\'Ivoire',
    code_postal: '',
    equipements: '',
    installations: '',
    responsable_nom: '',
    responsable_telephone: '',
    responsable_email: '',
    statut: 'ACTIF',
    est_operational: true,
    horaires_ouverture: '',
    site: 1,
    notes: ''
  });

  const storeTypes = [
    { value: 'DEPOT', label: 'Dépôt' },
    { value: 'MAGASIN', label: 'Magasin' },
    { value: 'ENTREPOT', label: 'Entrepôt' },
    { value: 'SILO', label: 'Silo' },
    { value: 'HANGAR', label: 'Hangar' },
    { value: 'PLATEFORME', label: 'Plateforme' }
  ];

  const statusOptions = [
    { value: 'ACTIF', label: 'Actif' },
    { value: 'INACTIF', label: 'Inactif' },
    { value: 'MAINTENANCE', label: 'Maintenance' },
    { value: 'FERME', label: 'Fermé' }
  ];

  const fetchStores = useCallback(async () => {
    try {
      setLoading(true);
      const params = {
        page: currentPage,
        page_size: pageSize,
        ordering: 'nom', // Tri alphabétique par nom
        search: searchTerm || undefined,
        type_magasin: filterType || undefined,
        statut: filterStatus || undefined
      };
      
      // Ajouter un timestamp pour éviter le cache
      const paramsWithCacheBust = {
        ...params,
        _t: Date.now()
      };
      const response = await apiService.get('/weighing/api/magasins/', { params: paramsWithCacheBust });
      
      if (response && response.data) {
        
        setStores(response.data.results || []);
        setTotalCount(response.data.count || 0);
        setTotalPages(Math.ceil((response.data.count || 0) / pageSize));
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Erreur inconnue');
    } finally {
      setLoading(false);
    }
  }, [currentPage, searchTerm, filterType, filterStatus]);

  useEffect(() => {
    fetchStores();
  }, [fetchStores]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      if (editingStore) {
        await apiService.put(`/weighing/api/magasins/${editingStore.id}/`, formData);
      } else {
        await apiService.post('/weighing/api/magasins/', formData);
      }

      setShowModal(false);
      setEditingStore(null);
      resetForm();
      fetchStores();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Erreur inconnue');
    }
  };

  const handleEdit = (store: Store) => {
    setEditingStore(store);
    setFormData({
      nom: store.nom,
      code: store.code,
      type_magasin: store.type_magasin,
      adresse: store.adresse,
      ville: store.ville,
      region: store.region,
      pays: store.pays,
      code_postal: store.code_postal,
      latitude: store.latitude,
      longitude: store.longitude,
      capacite_maximale: store.capacite_maximale,
      surface: store.surface,
      hauteur: store.hauteur,
      equipements: store.equipements,
      installations: store.installations,
      responsable_nom: store.responsable_nom,
      responsable_telephone: store.responsable_telephone,
      responsable_email: store.responsable_email,
      statut: store.statut,
      est_operational: store.est_operational,
      horaires_ouverture: store.horaires_ouverture,
      site: store.site,
      notes: store.notes
    });
    setShowModal(true);
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Êtes-vous sûr de vouloir supprimer ce magasin ?')) return;

    try {
      await apiService.delete(`/weighing/api/magasins/${id}/`);
      fetchStores();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Erreur inconnue');
    }
  };

  const resetForm = () => {
    setFormData({
      nom: '',
      code: '',
      type_magasin: 'MAGASIN',
      adresse: '',
      ville: '',
      region: '',
      pays: 'Côte d\'Ivoire',
      code_postal: '',
      equipements: '',
      installations: '',
      responsable_nom: '',
      responsable_telephone: '',
      responsable_email: '',
      statut: 'ACTIF',
      est_operational: true,
      horaires_ouverture: '',
      site: 1,
      notes: ''
    });
  };

  // Fonctions de pagination
  const handlePageChange = (page: number) => {
    setCurrentPage(page);
  };

  const handleSearchChange = (value: string) => {
    setSearchTerm(value);
    setCurrentPage(1); // Reset à la première page lors de la recherche
  };

  const handleFilterChange = (filterType: string, value: string) => {
    switch (filterType) {
      case 'type':
        setFilterType(value);
        break;
      case 'status':
        setFilterStatus(value);
        break;
    }
    setCurrentPage(1); // Reset à la première page lors du filtrage
  };

  const getStoreIcon = (type?: string) => {
    if (!type) return <Store className="h-5 w-5" />;
    switch (type) {
      case 'DEPOT': return <Package className="h-5 w-5" />;
      case 'ENTREPOT': return <Warehouse className="h-5 w-5" />;
      case 'SILO': return <Building2 className="h-5 w-5" />;
      default: return <Store className="h-5 w-5" />;
    }
  };

  // Le filtrage est maintenant géré côté serveur

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-signal-teal"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header avec actions */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center space-y-4 sm:space-y-0">
        <div>
          <h3 className="text-lg font-medium text-gray-900">Gestion des Magasins</h3>
          <p className="text-sm text-gray-600">Gérez les magasins, dépôts et entrepôts</p>
        </div>
        <button
          onClick={() => {
            resetForm();
            setEditingStore(null);
            setShowModal(true);
          }}
          className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-signal-teal hover:bg-signal-teal-dark focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-signal-teal"
        >
          <PlusIcon className="h-4 w-4 mr-2" />
          Nouveau Magasin
        </button>
      </div>

      {/* Filtres et recherche */}
      <div className="bg-white p-4 rounded-lg border border-gray-200">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="relative">
            <MagnifyingGlassIcon className="h-5 w-5 absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
            <input
              type="text"
              placeholder="Rechercher..."
              value={searchTerm}
              onChange={(e) => handleSearchChange(e.target.value)}
              className="pl-10 w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
            />
          </div>
          <select
            value={filterType}
            onChange={(e) => handleFilterChange('type', e.target.value)}
            className="border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
          >
            <option value="">Tous les types</option>
            {storeTypes.map(type => (
              <option key={type.value} value={type.value}>{type.label}</option>
            ))}
          </select>
          <select
            value={filterStatus}
            onChange={(e) => handleFilterChange('status', e.target.value)}
            className="border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
          >
            <option value="">Tous les statuts</option>
            {statusOptions.map(status => (
              <option key={status.value} value={status.value}>{status.label}</option>
            ))}
          </select>
        </div>
      </div>

      {/* Liste des magasins */}
      <div className="bg-white shadow-sm rounded-lg border border-gray-200">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Magasin
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Type
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Localisation
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Responsable
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Statut
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {stores && stores.length > 0 ? stores.map((store) => (
                <tr key={store.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="flex items-center">
                      <div className="flex-shrink-0 h-10 w-10">
                        <div className="h-10 w-10 rounded-full bg-teal-100 flex items-center justify-center">
                          {getStoreIcon(store.type_magasin)}
                        </div>
                      </div>
                      <div className="ml-4">
                        <div className="text-sm font-medium text-gray-900">{store.nom}</div>
                        <div className="text-sm text-gray-500">{store.code}</div>
                      </div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                      {store.type_magasin_display}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm text-gray-900">{store.ville}</div>
                    <div className="text-sm text-gray-500">{store.region}</div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm text-gray-900">{store.responsable_nom}</div>
                    <div className="text-sm text-gray-500">{store.responsable_telephone}</div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="flex items-center">
                      {store.est_operational ? (
                        <CheckCircleIcon className="h-5 w-5 text-green-500 mr-1" />
                      ) : (
                        <XCircleIcon className="h-5 w-5 text-red-500 mr-1" />
                      )}
                      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                        store.statut === 'ACTIF' ? 'bg-green-100 text-green-800' :
                        store.statut === 'INACTIF' ? 'bg-red-100 text-red-800' :
                        store.statut === 'MAINTENANCE' ? 'bg-yellow-100 text-yellow-800' :
                        'bg-gray-100 text-gray-800'
                      }`}>
                        {store.statut_display}
                      </span>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                    <div className="flex space-x-2">
                      <button
                        onClick={() => handleEdit(store)}
                        className="text-signal-teal hover:text-signal-teal-dark"
                      >
                        <PencilIcon className="h-4 w-4" />
                      </button>
                      <button
                        onClick={() => handleDelete(store.id)}
                        className="text-red-600 hover:text-red-900"
                      >
                        <TrashIcon className="h-4 w-4" />
                      </button>
                    </div>
                  </td>
                </tr>
              )) : (
                <tr>
                  <td colSpan={6} className="px-6 py-12 text-center text-gray-500">
                    <div className="flex flex-col items-center">
                      <Store className="h-12 w-12 text-gray-400 mb-4" />
                      <h3 className="text-lg font-medium text-gray-900 mb-2">Aucun magasin</h3>
                      <p className="text-sm text-gray-500">
                        {searchTerm || filterType || filterStatus 
                          ? 'Aucun magasin ne correspond à vos critères de recherche.' 
                          : 'Commencez par ajouter votre premier magasin.'
                        }
                      </p>
                      {!searchTerm && !filterType && !filterStatus && (
                        <button
                          onClick={() => {
                            resetForm();
                            setEditingStore(null);
                            setShowModal(true);
                          }}
                          className="mt-4 inline-flex items-center px-4 py-2 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-signal-teal hover:bg-signal-teal-dark focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-signal-teal"
                        >
                          <PlusIcon className="h-5 w-5 mr-2" />
                          Ajouter un magasin
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
        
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

      {/* Modal de création/édition */}
      {showModal && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-[10000]">
          <div className="relative top-20 mx-auto p-5 border w-11/12 md:w-3/4 lg:w-1/2 shadow-lg rounded-md bg-white">
            <div className="mt-3">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-medium text-gray-900">
                  {editingStore ? 'Modifier le Magasin' : 'Nouveau Magasin'}
                </h3>
                <button
                  onClick={() => setShowModal(false)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <XCircleIcon className="h-6 w-6" />
                </button>
              </div>

              <form onSubmit={handleSubmit} className="space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Nom *</label>
                    <input
                      type="text"
                      required
                      value={formData.nom}
                      onChange={(e) => setFormData({...formData, nom: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Code *</label>
                    <input
                      type="text"
                      required
                      value={formData.code}
                      onChange={(e) => setFormData({...formData, code: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                    />
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Type</label>
                    <select
                      value={formData.type_magasin}
                      onChange={(e) => setFormData({...formData, type_magasin: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                    >
                      {storeTypes.map(type => (
                        <option key={type.value} value={type.value}>{type.label}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Statut</label>
                    <select
                      value={formData.statut}
                      onChange={(e) => setFormData({...formData, statut: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                    >
                      {statusOptions.map(status => (
                        <option key={status.value} value={status.value}>{status.label}</option>
                      ))}
                    </select>
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700">Adresse</label>
                  <textarea
                    rows={2}
                    value={formData.adresse}
                    onChange={(e) => setFormData({...formData, adresse: e.target.value})}
                    className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                  />
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Ville</label>
                    <input
                      type="text"
                      value={formData.ville}
                      onChange={(e) => setFormData({...formData, ville: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Région</label>
                    <input
                      type="text"
                      value={formData.region}
                      onChange={(e) => setFormData({...formData, region: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Code Postal</label>
                    <input
                      type="text"
                      value={formData.code_postal}
                      onChange={(e) => setFormData({...formData, code_postal: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                    />
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Capacité Max (t)</label>
                    <input
                      type="number"
                      step="0.01"
                      value={formData.capacite_maximale || ''}
                      onChange={(e) => setFormData({...formData, capacite_maximale: parseFloat(e.target.value) || undefined})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Surface (m²)</label>
                    <input
                      type="number"
                      step="0.01"
                      value={formData.surface || ''}
                      onChange={(e) => setFormData({...formData, surface: parseFloat(e.target.value) || undefined})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Hauteur (m)</label>
                    <input
                      type="number"
                      step="0.01"
                      value={formData.hauteur || ''}
                      onChange={(e) => setFormData({...formData, hauteur: parseFloat(e.target.value) || undefined})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                    />
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Équipements</label>
                    <textarea
                      rows={3}
                      value={formData.equipements}
                      onChange={(e) => setFormData({...formData, equipements: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Installations</label>
                    <textarea
                      rows={3}
                      value={formData.installations}
                      onChange={(e) => setFormData({...formData, installations: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                    />
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Responsable</label>
                    <input
                      type="text"
                      value={formData.responsable_nom}
                      onChange={(e) => setFormData({...formData, responsable_nom: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Téléphone</label>
                    <input
                      type="tel"
                      value={formData.responsable_telephone}
                      onChange={(e) => setFormData({...formData, responsable_telephone: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Email</label>
                    <input
                      type="email"
                      value={formData.responsable_email}
                      onChange={(e) => setFormData({...formData, responsable_email: e.target.value})}
                      className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700">Horaires d'ouverture</label>
                  <textarea
                    rows={2}
                    value={formData.horaires_ouverture}
                    onChange={(e) => setFormData({...formData, horaires_ouverture: e.target.value})}
                    className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700">Notes</label>
                  <textarea
                    rows={3}
                    value={formData.notes}
                    onChange={(e) => setFormData({...formData, notes: e.target.value})}
                    className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                  />
                </div>

                <div className="flex items-center">
                  <input
                    type="checkbox"
                    id="est_operational"
                    checked={formData.est_operational}
                    onChange={(e) => setFormData({...formData, est_operational: e.target.checked})}
                    className="h-4 w-4 text-signal-teal focus:ring-signal-teal border-gray-300 rounded"
                  />
                  <label htmlFor="est_operational" className="ml-2 block text-sm text-gray-900">
                    Magasin opérationnel
                  </label>
                </div>

                <div className="flex justify-end space-x-3 pt-4">
                  <button
                    type="button"
                    onClick={() => setShowModal(false)}
                    className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-signal-teal"
                  >
                    Annuler
                  </button>
                  <button
                    type="submit"
                    className="px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-signal-teal hover:bg-signal-teal-dark focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-signal-teal"
                  >
                    {editingStore ? 'Modifier' : 'Créer'}
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      )}

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-md p-4">
          <div className="flex">
            <div className="flex-shrink-0">
              <XCircleIcon className="h-5 w-5 text-red-400" />
            </div>
            <div className="ml-3">
              <h3 className="text-sm font-medium text-red-800">Erreur</h3>
              <div className="mt-2 text-sm text-red-700">{error}</div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default StoreManagement;
