import React, { useState, useEffect } from 'react';
import weighingService from '@/services/weighing';
import { PeseeStatistiques } from '@/types';

const WeighingStats: React.FC = () => {
  const [stats, setStats] = useState<PeseeStatistiques | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    try {
      setLoading(true);
      setError('');
      
      const response = await weighingService.getStatistiquesPesées();
      
      if (response.success && response.data) {
        setStats(response.data);
      } else {
        setError(response.message || 'Erreur lors du chargement des statistiques');
      }
    } catch (err: any) {
      setError('Erreur lors du chargement des statistiques: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center justify-center p-8">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
          <span className="ml-2">Chargement des statistiques...</span>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <div className="text-center p-4">
          <div className="text-red-500 mb-2">⚠️</div>
          <p className="text-red-600">{error}</p>
          <button
            onClick={loadStats}
            className="mt-3 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
          >
            Réessayer
          </button>
        </div>
      </div>
    );
  }

  if (!stats) {
    return null;
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-lg font-semibold text-gray-800">
          Statistiques des Pesées
        </h3>
        <button
          onClick={loadStats}
          className="text-blue-600 hover:text-blue-800 text-sm font-medium"
        >
          Actualiser
        </button>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-blue-50 rounded-lg p-4 text-center">
          <div className="text-2xl font-bold text-blue-600">
            {(stats.total_pesees || 0).toLocaleString('fr-FR')}
          </div>
          <div className="text-sm text-blue-800 font-medium">Total Pesées</div>
        </div>

        <div className="bg-yellow-50 rounded-lg p-4 text-center">
          <div className="text-2xl font-bold text-yellow-600">
            {(stats.pesees_en_cours || 0).toLocaleString('fr-FR')}
          </div>
          <div className="text-sm text-yellow-800 font-medium">En Cours</div>
        </div>

        <div className="bg-green-50 rounded-lg p-4 text-center">
          <div className="text-2xl font-bold text-green-600">
            {(stats.pesees_completees || 0).toLocaleString('fr-FR')}
          </div>
          <div className="text-sm text-green-800 font-medium">Complétées</div>
        </div>

        <div className="bg-red-50 rounded-lg p-4 text-center">
          <div className="text-2xl font-bold text-red-600">
            {(stats.pesees_refoulees || 0).toLocaleString('fr-FR')}
          </div>
          <div className="text-sm text-red-800 font-medium">Refoulées</div>
        </div>
      </div>

      <div className="mt-6">
        <div className="bg-gray-50 rounded-lg p-4">
          <h4 className="font-medium text-gray-800 mb-3">Répartition des statuts</h4>
          <div className="space-y-2">
            <div className="flex justify-between items-center">
              <span className="text-sm text-gray-600">En attente de tare</span>
              <span className="font-medium">{stats.pesees_en_attente || 0}</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div 
                className="bg-blue-600 h-2 rounded-full" 
                style={{ 
                  width: `${stats.total_pesees > 0 ? ((stats.pesees_en_attente || 0) / stats.total_pesees) * 100 : 0}%` 
                }}
              ></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default WeighingStats;
