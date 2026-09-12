import React, { useState, useEffect } from 'react';
import statisticsService, { StatisticsData, TimeSeriesData } from '@/services/statisticsService';
import { format, startOfDay, endOfDay, subDays } from 'date-fns';

const DashboardTest: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string>('');
  const [generalStats, setGeneralStats] = useState<StatisticsData | null>(null);
  const [todayStats, setTodayStats] = useState<StatisticsData | null>(null);
  const [timeSeriesData, setTimeSeriesData] = useState<TimeSeriesData[]>([]);
  const [chartPeriod, setChartPeriod] = useState('7');

  const loadDashboardData = async () => {
    setLoading(true);
    setError('');

    try {
      const today = new Date();
      const todayStart = format(startOfDay(today), 'yyyy-MM-dd');
      const todayEnd = format(endOfDay(today), 'yyyy-MM-dd');
      
      // Calculer la période pour les graphiques
      const periodDays = parseInt(chartPeriod);
      const chartStart = format(startOfDay(subDays(today, periodDays - 1)), 'yyyy-MM-dd');
      const chartEnd = format(endOfDay(today), 'yyyy-MM-dd');

      // Charger toutes les données en parallèle
      const [generalStatsData, todayStatsData, timeSeriesDataResult] = await Promise.all([
        statisticsService.getGeneralStats(),
        statisticsService.getGeneralStats({
          start_date: todayStart,
          end_date: todayEnd
        }),
        statisticsService.getTimeSeriesData({
          period: 'day',
          start_date: chartStart,
          end_date: chartEnd
        })
      ]);

      setGeneralStats(generalStatsData);
      setTodayStats(todayStatsData);
      setTimeSeriesData(timeSeriesDataResult);

    } catch (err: any) {
      setError('Erreur lors du chargement des données: ' + err.message);
      console.error('Erreur DashboardTest:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboardData();
  }, [chartPeriod]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        <span className="ml-3 text-gray-600">Chargement des données du tableau de bord...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
        <div className="flex items-center">
          <i className="fas fa-exclamation-triangle mr-2"></i>
          <span>{error}</span>
        </div>
        <button
          onClick={loadDashboardData}
          className="mt-3 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors"
        >
          Réessayer
        </button>
      </div>
    );
  }

  const complianceRate = todayStats && todayStats.total_pesées > 0 
    ? Math.round((todayStats.pesées_complétées / todayStats.total_pesées) * 100 * 10) / 10
    : 0;

  const rejectionRate = todayStats && todayStats.total_pesées > 0 
    ? Math.round((todayStats.pesées_refoulées / todayStats.total_pesées) * 100 * 10) / 10
    : 0;

  return (
    <div className="p-6 space-y-8">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold text-gray-900">Test du Tableau de Bord</h2>
        <div className="flex gap-4">
          <select 
            value={chartPeriod}
            onChange={(e) => setChartPeriod(e.target.value)}
            className="px-3 py-2 border border-gray-300 rounded-lg"
          >
            <option value="7">7 derniers jours</option>
            <option value="30">30 derniers jours</option>
            <option value="90">3 derniers mois</option>
          </select>
          <button
            onClick={loadDashboardData}
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            <i className="fas fa-refresh mr-2"></i>
            Actualiser
          </button>
        </div>
      </div>

      {/* Statistiques générales */}
      {generalStats && (
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Statistiques Générales</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="text-center">
              <p className="text-sm text-gray-600">Total Pesées</p>
              <p className="text-2xl font-bold text-blue-600">{generalStats.total_pesées}</p>
            </div>
            <div className="text-center">
              <p className="text-sm text-gray-600">Complétées</p>
              <p className="text-2xl font-bold text-green-600">{generalStats.pesées_complétées}</p>
            </div>
            <div className="text-center">
              <p className="text-sm text-gray-600">Refoulées</p>
              <p className="text-2xl font-bold text-red-600">{generalStats.pesées_refoulées}</p>
            </div>
            <div className="text-center">
              <p className="text-sm text-gray-600">En Cours</p>
              <p className="text-2xl font-bold text-yellow-600">{generalStats.pesées_en_cours}</p>
            </div>
          </div>
          <div className="mt-4 grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="text-center">
              <p className="text-sm text-gray-600">Poids Total Brut</p>
              <p className="text-lg font-bold text-gray-900">{Math.round(generalStats.poids_total_brut / 1000)}t</p>
            </div>
            <div className="text-center">
              <p className="text-sm text-gray-600">Poids Total Net</p>
              <p className="text-lg font-bold text-gray-900">{Math.round(generalStats.poids_total_net / 1000)}t</p>
            </div>
            <div className="text-center">
              <p className="text-sm text-gray-600">Poids Moyen Brut</p>
              <p className="text-lg font-bold text-gray-900">{Math.round(generalStats.poids_moyen_brut / 1000)}t</p>
            </div>
            <div className="text-center">
              <p className="text-sm text-gray-600">Poids Moyen Net</p>
              <p className="text-lg font-bold text-gray-900">{Math.round(generalStats.poids_moyen_net / 1000)}t</p>
            </div>
          </div>
        </div>
      )}

      {/* Statistiques d'aujourd'hui */}
      {todayStats && (
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Statistiques d'Aujourd'hui</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="text-center">
              <p className="text-sm text-gray-600">Pesées Aujourd'hui</p>
              <p className="text-2xl font-bold text-blue-600">{todayStats.total_pesées}</p>
            </div>
            <div className="text-center">
              <p className="text-sm text-gray-600">Complétées</p>
              <p className="text-2xl font-bold text-green-600">{todayStats.pesées_complétées}</p>
            </div>
            <div className="text-center">
              <p className="text-sm text-gray-600">Refoulées</p>
              <p className="text-2xl font-bold text-red-600">{todayStats.pesées_refoulées}</p>
            </div>
            <div className="text-center">
              <p className="text-sm text-gray-600">En Cours</p>
              <p className="text-2xl font-bold text-yellow-600">{todayStats.pesées_en_cours}</p>
            </div>
          </div>
          <div className="mt-4 grid grid-cols-2 gap-4">
            <div className="text-center">
              <p className="text-sm text-gray-600">Taux de Conformité</p>
              <p className="text-lg font-bold text-green-600">{complianceRate}%</p>
            </div>
            <div className="text-center">
              <p className="text-sm text-gray-600">Taux de Refoulement</p>
              <p className="text-lg font-bold text-red-600">{rejectionRate}%</p>
            </div>
          </div>
        </div>
      )}

      {/* Données temporelles */}
      {timeSeriesData.length > 0 && (
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Données Temporelles ({chartPeriod} derniers jours)</h3>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Date</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Total</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Complétées</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Refoulées</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">En Cours</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Poids Total</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {timeSeriesData.map((item, index) => (
                  <tr key={index}>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {format(new Date(item.date), 'dd/MM/yyyy')}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{item.total}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{item.completed}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{item.rejected}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{item.in_progress}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {Math.round(item.weight_total / 1000)}t
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Informations sur les endpoints */}
      <div className="bg-blue-50 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-blue-900 mb-4">
          <i className="fas fa-info-circle mr-2"></i>
          Endpoints Utilisés
        </h3>
        <div className="text-sm text-blue-700">
          <ul className="space-y-1">
            <li>• <code>GET /api/v1/weighing/api/statistics/general_stats/</code> - Statistiques générales</li>
            <li>• <code>GET /api/v1/weighing/api/statistics/time_series/</code> - Données temporelles</li>
          </ul>
          <p className="mt-3">
            <strong>Paramètres utilisés :</strong>
          </p>
          <ul className="space-y-1 ml-4">
            <li>• <code>start_date</code> : {format(startOfDay(subDays(new Date(), parseInt(chartPeriod) - 1)), 'yyyy-MM-dd')}</li>
            <li>• <code>end_date</code> : {format(endOfDay(new Date()), 'yyyy-MM-dd')}</li>
            <li>• <code>period</code> : day</li>
          </ul>
        </div>
      </div>
    </div>
  );
};

export default DashboardTest;
