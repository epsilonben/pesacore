import React, { useState } from 'react';
import { Pesée, PeséeUpdate } from '../types';
import apiService from '../services/api';

interface PeseeDetailsProps {
  pesée: Pesée;
  onUpdate: (pesée: Pesée) => void;
}

const PeseeDetails: React.FC<PeseeDetailsProps> = ({ pesée, onUpdate }) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  
  // État pour la deuxième pesée
  const [showTareForm, setShowTareForm] = useState(false);
  const [tareData, setTareData] = useState({
    poids_tare: 0,
    observations_finales: ''
  });

  // État pour les observations
  const [showObservationForm, setShowObservationForm] = useState(false);
  const [observation, setObservation] = useState('');

  // État pour le refus
  const [showRefusForm, setShowRefusForm] = useState(false);
  const [motifRefus, setMotifRefus] = useState('');

  const handleTareSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (tareData.poids_tare <= 0) {
      setError('Le poids tare doit être supérieur à 0');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      
      const updateData: PeséeUpdate = {
        poids_tare: tareData.poids_tare,
        observations: tareData.observations_finales,
        statut: 'COMPLETEE'
      };

      const response = await apiService.patch(`/pesées/${pesée.id}/`, updateData);
      onUpdate(response.data.data);
      
      setSuccess('Deuxième pesée effectuée avec succès !');
      setShowTareForm(false);
      setTareData({ poids_tare: 0, observations_finales: '' });
      
    } catch (error: any) {
      setError(error.response?.data?.message || 'Erreur lors de la deuxième pesée');
    } finally {
      setLoading(false);
    }
  };

  const handleObservationSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!observation.trim()) {
      setError('L\'observation est requise');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      
      const response = await apiService.post(`/pesées/${pesée.id}/observations/`, { observation });
      onUpdate(response.data.data);
      
      setSuccess('Observation ajoutée avec succès !');
      setShowObservationForm(false);
      setObservation('');
      
    } catch (error: any) {
      setError(error.response?.data?.message || 'Erreur lors de l\'ajout de l\'observation');
    } finally {
      setLoading(false);
    }
  };

  const handleRefusSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!motifRefus.trim()) {
      setError('Le motif du refus est requis');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      
      const response = await apiService.post(`/pesées/${pesée.id}/refuser/`, { motif: motifRefus });
      onUpdate(response.data.data.pesée);
      
      setSuccess('Pesée refusée avec succès !');
      setShowRefusForm(false);
      setMotifRefus('');
      
    } catch (error: any) {
      setError(error.response?.data?.message || 'Erreur lors du refus de la pesée');
    } finally {
      setLoading(false);
    }
  };

  const calculerPoidsNet = () => {
    const poidsBrut = Number(pesée.poids_brut);
    const poidsTare = Number(pesée.poids_tare);
    if (poidsBrut && poidsTare && !isNaN(poidsBrut) && !isNaN(poidsTare)) {
      return poidsBrut - poidsTare;
    }
    return null;
  };

  const getStatusColor = (statut: string) => {
    switch (statut) {
      case 'EN_COURS':
        return 'bg-yellow-100 text-yellow-800';
      case 'EN_ATTENTE_TARE':
        return 'bg-blue-100 text-blue-800';
      case 'COMPLETEE':
        return 'bg-green-100 text-green-800';
      case 'REFOULEE':
        return 'bg-red-100 text-red-800';
      case 'ANNULEE':
        return 'bg-gray-100 text-gray-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <div className="bg-white shadow-lg rounded-lg">
      {/* En-tête avec statut */}
      <div className="px-6 py-4 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl font-bold text-gray-900">
              Pesée {pesée.reference}
            </h2>
            <p className="mt-1 text-sm text-gray-600">
              Créée le {pesée.date_heure ? new Date(pesée.date_heure).toLocaleString('fr-FR') : 'Date inconnue'}
            </p>
          </div>
          <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(pesée.statut)}`}>
            {pesée.statut_display}
          </span>
        </div>
      </div>

      {/* Messages d'erreur et de succès */}
      {error && (
        <div className="mx-6 mt-4 bg-red-50 border border-red-200 rounded-md p-4">
          <div className="text-sm text-red-700">{error}</div>
        </div>
      )}

      {success && (
        <div className="mx-6 mt-4 bg-green-50 border border-green-200 rounded-md p-4">
          <div className="text-sm text-green-700">{success}</div>
        </div>
      )}

      {/* Informations de la pesée */}
      <div className="px-6 py-4 space-y-6">
        {/* Poids */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-blue-50 p-4 rounded-lg">
            <h3 className="text-sm font-medium text-blue-800">Poids Brut</h3>
            <p className="mt-2 text-3xl font-bold text-blue-900">{pesée.poids_brut} kg</p>
          </div>
          
          <div className="bg-yellow-50 p-4 rounded-lg">
            <h3 className="text-sm font-medium text-yellow-800">Poids Tare</h3>
            <p className="mt-2 text-3xl font-bold text-yellow-900">
              {pesée.poids_tare ? `${pesée.poids_tare} kg` : 'Non pesé'}
            </p>
          </div>
          
          <div className="bg-green-50 p-4 rounded-lg">
            <h3 className="text-sm font-medium text-green-800">Poids Net</h3>
            <p className="mt-2 text-3xl font-bold text-green-900">
              {calculerPoidsNet() ? `${calculerPoidsNet()} kg` : 'Non calculé'}
            </p>
          </div>
        </div>

        {/* Détails du transport */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h3 className="text-lg font-medium text-gray-900 mb-4">Transport</h3>
            <dl className="space-y-3">
              <div>
                <dt className="text-sm font-medium text-gray-500">Camion</dt>
                <dd className="text-sm text-gray-900">{pesée.camion_immatriculation}</dd>
              </div>
              <div>
                <dt className="text-sm font-medium text-gray-500">Chauffeur</dt>
                <dd className="text-sm text-gray-900">{pesée.chauffeur_nom}</dd>
              </div>
            </dl>
          </div>

          <div>
            <h3 className="text-lg font-medium text-gray-900 mb-4">Marchandise</h3>
            <dl className="space-y-3">
              <div>
                <dt className="text-sm font-medium text-gray-500">Produit</dt>
                <dd className="text-sm text-gray-900">{pesée.produit_nom}</dd>
              </div>
              <div>
                <dt className="text-sm font-medium text-gray-500">Fournisseur</dt>
                <dd className="text-sm text-gray-900">{pesée.fournisseur_nom}</dd>
              </div>
            </dl>
          </div>
        </div>

        {/* Observations */}
        {pesée.observations && (
          <div>
            <h3 className="text-lg font-medium text-gray-900 mb-4">Observations</h3>
            <div className="space-y-3">
              <div>
                <h4 className="text-sm font-medium text-gray-700">Observations</h4>
                <p className="text-sm text-gray-900 bg-gray-50 p-3 rounded">{pesée.observations}</p>
              </div>
            </div>
          </div>
        )}

        {/* Actions */}
        {pesée.statut === 'EN_ATTENTE_TARE' && (
          <div className="border-t border-gray-200 pt-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">Actions disponibles</h3>
            <div className="flex flex-wrap gap-3">
              <button
                onClick={() => setShowTareForm(true)}
                className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
              >
                Effectuer la deuxième pesée
              </button>
              
              <button
                onClick={() => setShowObservationForm(true)}
                className="inline-flex items-center px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
              >
                Ajouter une observation
              </button>
              
              <button
                onClick={() => setShowRefusForm(true)}
                className="inline-flex items-center px-4 py-2 border border-red-300 text-sm font-medium rounded-md text-red-700 bg-white hover:bg-red-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500"
              >
                Refuser la pesée
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Formulaire pour la deuxième pesée */}
      {showTareForm && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
            <div className="mt-3">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Deuxième pesée - Tare</h3>
              <form onSubmit={handleTareSubmit} className="space-y-4">
                <div>
                  <label htmlFor="poids_tare" className="block text-sm font-medium text-gray-700">
                    Poids Tare (kg) *
                  </label>
                  <input
                    type="number"
                    id="poids_tare"
                    value={tareData.poids_tare}
                    onChange={(e) => setTareData(prev => ({ ...prev, poids_tare: parseFloat(e.target.value) || 0 }))}
                    step="0.01"
                    min="0"
                    className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                    required
                  />
                </div>
                
                <div>
                  <label htmlFor="observations_finales" className="block text-sm font-medium text-gray-700">
                    Observations finales
                  </label>
                  <textarea
                    id="observations_finales"
                    value={tareData.observations_finales}
                    onChange={(e) => setTareData(prev => ({ ...prev, observations_finales: e.target.value }))}
                    rows={3}
                    className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                  />
                </div>

                <div className="flex justify-end space-x-3">
                  <button
                    type="button"
                    onClick={() => setShowTareForm(false)}
                    className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
                  >
                    Annuler
                  </button>
                  <button
                    type="submit"
                    disabled={loading}
                    className="px-4 py-2 border border-transparent rounded-md text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 disabled:opacity-50"
                  >
                    {loading ? 'Enregistrement...' : 'Enregistrer'}
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      )}

      {/* Formulaire pour ajouter une observation */}
      {showObservationForm && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
            <div className="mt-3">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Ajouter une observation</h3>
              <form onSubmit={handleObservationSubmit} className="space-y-4">
                <div>
                  <label htmlFor="observation" className="block text-sm font-medium text-gray-700">
                    Observation *
                  </label>
                  <textarea
                    id="observation"
                    value={observation}
                    onChange={(e) => setObservation(e.target.value)}
                    rows={3}
                    className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                    required
                  />
                </div>

                <div className="flex justify-end space-x-3">
                  <button
                    type="button"
                    onClick={() => setShowObservationForm(false)}
                    className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
                  >
                    Annuler
                  </button>
                  <button
                    type="submit"
                    disabled={loading}
                    className="px-4 py-2 border border-transparent rounded-md text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 disabled:opacity-50"
                  >
                    {loading ? 'Ajout...' : 'Ajouter'}
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      )}

      {/* Formulaire pour refuser la pesée */}
      {showRefusForm && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
            <div className="mt-3">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Refuser la pesée</h3>
              <form onSubmit={handleRefusSubmit} className="space-y-4">
                <div>
                  <label htmlFor="motif" className="block text-sm font-medium text-gray-700">
                    Motif du refus *
                  </label>
                  <textarea
                    id="motif"
                    value={motifRefus}
                    onChange={(e) => setMotifRefus(e.target.value)}
                    rows={3}
                    className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                    placeholder="Expliquez le motif du refus..."
                    required
                  />
                </div>

                <div className="flex justify-end space-x-3">
                  <button
                    type="button"
                    onClick={() => setShowRefusForm(false)}
                    className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
                  >
                    Annuler
                  </button>
                  <button
                    type="submit"
                    disabled={loading}
                    className="px-4 py-2 border border-transparent rounded-md text-sm font-medium text-white bg-red-600 hover:bg-red-700 disabled:opacity-50"
                  >
                    {loading ? 'Refus...' : 'Refuser'}
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default PeseeDetails;
