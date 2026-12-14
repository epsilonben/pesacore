import React, { useEffect, useMemo, useState } from 'react';
import { format, startOfDay, endOfDay, subDays } from 'date-fns';
import { useWeighing } from '@/contexts/WeighingContext';
import statisticsService, {
  StatisticsData,
  TimeSeriesData,
} from '@/services/statisticsService';
import weighingService from '@/services/weighing';
import { lotService } from '@/services/lotService';
import { KpiStatCards, type KpiCard } from '@/components/dashboard/KpiStatCards';
import { ActivityStackedChart } from '@/components/dashboard/ActivityStackedChart';
import { AlertsPanel } from '@/components/dashboard/AlertsPanel';
import { QuickActionsPanel } from '@/components/dashboard/QuickActionsPanel';
import {
  RecentLotsTable,
  RecentMovementsTable,
  RecentOperationsTable,
  type RecentLot,
  type RecentMovement,
  type RecentOp,
} from '@/components/dashboard/RecentTables';
import stockService from '@/services/stockService';

const TEAL = '#13B8A6';
const ORANGE = '#E8963E';
const GREEN = '#2BC48A';
const PURPLE = '#7C5CF0';

function mapPeseeStatus(raw?: string): RecentOp['status'] {
  const s = (raw || '').toUpperCase();
  if (s.includes('REFoul') || s.includes('REJECT') || s === 'REFOULEE' || s === 'REFUSEE') {
    return 'rejected';
  }
  if (s.includes('COMPLET') || s === 'TERMINEE' || s === 'VALIDEE') return 'completed';
  if (s.includes('ATTENTE') || s.includes('PENDING')) return 'pending';
  return 'progress';
}

function mapLotStatus(raw?: string): RecentLot['status'] {
  const s = (raw || '').toUpperCase();
  if (s.includes('ANOM') || s.includes('REJECT') || s.includes('BLOQ')) return 'reject';
  if (s.includes('COURS') || s.includes('PENDING') || s.includes('OUVERT')) return 'pending';
  return 'good';
}

const DashboardPage: React.FC = () => {
  const { clearWeighing } = useWeighing();
  const [chartPeriod, setChartPeriod] = useState('7');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [generalStats, setGeneralStats] = useState<StatisticsData | null>(null);
  const [todayStats, setTodayStats] = useState<StatisticsData | null>(null);
  const [weekStats, setWeekStats] = useState<StatisticsData | null>(null);
  const [prevWeekStats, setPrevWeekStats] = useState<StatisticsData | null>(null);
  const [timeSeriesData, setTimeSeriesData] = useState<TimeSeriesData[]>([]);
  const [recentOps, setRecentOps] = useState<RecentOp[]>([]);
  const [recentMovements, setRecentMovements] = useState<RecentMovement[]>([]);
  const [recentLots, setRecentLots] = useState<RecentLot[]>([]);

  useEffect(() => {
    loadDashboardData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [chartPeriod]);

  const loadDashboardData = async () => {
    setLoading(true);
    setError('');
    try {
      const today = new Date();
      const todayStart = format(startOfDay(today), 'yyyy-MM-dd');
      const todayEnd = format(endOfDay(today), 'yyyy-MM-dd');
      const periodDays = parseInt(chartPeriod, 10);
      const chartStart = format(startOfDay(subDays(today, periodDays - 1)), 'yyyy-MM-dd');
      const chartEnd = format(endOfDay(today), 'yyyy-MM-dd');
      const weekStart = format(startOfDay(subDays(today, 6)), 'yyyy-MM-dd');
      const prevWeekStart = format(startOfDay(subDays(today, 13)), 'yyyy-MM-dd');
      const prevWeekEnd = format(endOfDay(subDays(today, 7)), 'yyyy-MM-dd');

      const [general, todayData, weekData, prevWeek, series] = await Promise.all([
        statisticsService.getGeneralStats(),
        statisticsService.getGeneralStats({ start_date: todayStart, end_date: todayEnd }),
        statisticsService.getGeneralStats({ start_date: weekStart, end_date: todayEnd }),
        statisticsService.getGeneralStats({ start_date: prevWeekStart, end_date: prevWeekEnd }),
        statisticsService.getTimeSeriesData({
          period: 'day',
          start_date: chartStart,
          end_date: chartEnd,
        }),
      ]);

      setGeneralStats(general);
      setTodayStats(todayData);
      setWeekStats(weekData);
      setPrevWeekStats(prevWeek);
      setTimeSeriesData(series);

      try {
        const peseesRes = await weighingService.getPesées({ page_size: 8, ordering: '-created_at' });
        const results = (peseesRes as any)?.results || (Array.isArray(peseesRes) ? peseesRes : []);
        setRecentOps(
          results.slice(0, 8).map((p: any) => {
            const created = p.created_at || p.date_pesee || p.updated_at;
            const d = created ? new Date(created) : new Date();
            return {
              id: p.id,
              date: format(d, 'dd/MM/yyyy'),
              time: format(d, 'HH:mm'),
              type: p.type_operation || p.type || 'Pesée',
              product: p.produit_nom || p.produit?.nom || p.produit_info?.nom || '—',
              partner:
                p.client_nom ||
                p.fournisseur_nom ||
                p.client?.nom ||
                p.fournisseur?.nom ||
                '—',
              status: mapPeseeStatus(p.statut || p.status),
            } as RecentOp;
          }),
        );
      } catch {
        setRecentOps([]);
      }

      try {
        const movRes = await stockService.getMouvementsStock();
        const movements = Array.isArray(movRes) ? movRes : [];
        setRecentMovements(
          movements.slice(0, 8).map((m: any) => {
            const created = m.date_mouvement || m.created_at;
            const d = created ? new Date(created) : new Date();
            const qty = m.quantite ?? m.quantity ?? 0;
            return {
              id: m.id,
              date: format(d, 'dd/MM/yyyy'),
              time: format(d, 'HH:mm'),
              type: m.sens_display || m.sens || m.type_sortie_display || 'Mouvement',
              product: m.produit_nom || m.produit_details?.nom || '—',
              warehouse:
                m.magasin_destination_nom ||
                m.magasin_source_nom ||
                m.magasin_destination_details?.nom ||
                m.magasin_source_details?.nom ||
                '—',
              quantity: `${Number(qty).toLocaleString('fr-FR')}`,
              status: mapPeseeStatus(m.statut || m.status || 'COMPLET'),
            } as RecentMovement;
          }),
        );
      } catch {
        setRecentMovements([]);
      }

      try {
        const lotsRes = await lotService.listLots({ page_size: 8, ordering: '-created_at' });
        const lots = (lotsRes as any)?.results || (Array.isArray(lotsRes) ? lotsRes : []);
        setRecentLots(
          lots.slice(0, 8).map((l: any) => ({
            id: l.id,
            code: l.code || l.reference || `LOT-${l.id}`,
            product: l.produit_nom || l.product_name || l.produit?.nom || '—',
            site: l.site_nom || l.site?.nom || l.current_site_name || '—',
            status: mapLotStatus(l.statut || l.status),
          })),
        );
      } catch {
        setRecentLots([]);
      }
    } catch (err: any) {
      setError('Erreur lors du chargement des données: ' + (err?.message || 'inconnue'));
    } finally {
      setLoading(false);
    }
  };

  const trendPct = (current: number, previous: number) => {
    if (!previous) return current > 0 ? 100 : 0;
    return Math.round(((current - previous) / previous) * 100);
  };

  const kpiCards: KpiCard[] = useMemo(() => {
    const w = weekStats;
    const p = prevWeekStats;
    const completed = w?.pesées_complétées || 0;
    const inProgress = w?.pesées_en_cours || 0;
    const waiting = w?.pesées_en_attente || 0;
    const rejected = w?.pesées_refoulées || 0;
    const totalIn = completed + inProgress + waiting;
    const totalOut = Math.max(0, Math.round((w?.poids_total_net || 0) / 1000));
    const prevIn =
      (p?.pesées_complétées || 0) + (p?.pesées_en_cours || 0) + (p?.pesées_en_attente || 0);
    const prevOut = Math.max(0, Math.round((p?.poids_total_net || 0) / 1000));
    const prevReject = p?.pesées_refoulées || 0;

    const tIn = trendPct(totalIn, prevIn);
    const tOut = trendPct(totalOut, prevOut);
    const tRej = trendPct(rejected, prevReject);

    return [
      {
        title: 'Pesées / entrées',
        total: totalIn,
        trendLabel: `${tIn >= 0 ? '↑' : '↓'} ${Math.abs(tIn)}% vs sem. préc.`,
        trendUp: tIn >= 0,
        icon: 'in',
        segments: [
          { label: 'Complétées', value: completed, color: TEAL },
          { label: 'En cours', value: inProgress, color: ORANGE },
          { label: 'En attente', value: waiting, color: GREEN },
          { label: 'Autres', value: Math.max(0, (w?.total_pesées || 0) - totalIn - rejected), color: PURPLE },
        ],
      },
      {
        title: 'Sorties (tonnes net)',
        total: totalOut,
        trendLabel: `${tOut >= 0 ? '↑' : '↓'} ${Math.abs(tOut)}% vs sem. préc.`,
        trendUp: tOut >= 0,
        icon: 'out',
        segments: [
          { label: 'Net total', value: totalOut, color: TEAL },
          {
            label: 'Brut',
            value: Math.max(0, Math.round((w?.poids_total_brut || 0) / 1000)),
            color: ORANGE,
          },
          {
            label: 'Moy. net',
            value: Math.max(0, Math.round((w?.poids_moyen_net || 0) / 1000)),
            color: GREEN,
          },
          {
            label: 'Moy. brut',
            value: Math.max(0, Math.round((w?.poids_moyen_brut || 0) / 1000)),
            color: PURPLE,
          },
        ],
      },
      {
        title: 'Refoulements / anomalies',
        total: rejected,
        trendLabel: `${tRej >= 0 ? '↑' : '↓'} ${Math.abs(tRej)}% vs sem. préc.`,
        trendUp: tRej <= 0,
        icon: 'alert',
        segments: [
          { label: 'Refoulées', value: rejected, color: PURPLE },
          { label: 'En cours', value: inProgress, color: ORANGE },
          { label: 'En attente', value: waiting, color: TEAL },
          { label: 'Complétées', value: completed, color: GREEN },
        ],
      },
    ];
  }, [weekStats, prevWeekStats]);

  if (loading) {
    return (
      <div className="p-5 sm:p-6">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-signal-teal" />
          <span className="ml-3 text-app-muted">Chargement du tableau de bord…</span>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-5 sm:p-6">
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-md">
          <p>{error}</p>
          <button
            onClick={loadDashboardData}
            className="mt-3 px-4 py-2 bg-signal-teal text-white rounded-md hover:bg-signal-teal-dark transition-colors"
          >
            Réessayer
          </button>
        </div>
      </div>
    );
  }

  const stockTons = Math.round((generalStats?.poids_total_net || 0) / 1000);

  return (
    <div className="p-4 sm:p-5 lg:p-6 space-y-[18px]">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-[22px] font-bold text-core-navy">Tableau de bord</h1>
        <button
          onClick={loadDashboardData}
          className="px-4 py-2.5 rounded-md bg-signal-teal hover:bg-signal-teal-dark text-white text-sm font-semibold shadow-card transition"
        >
          Actualiser
        </button>
      </div>

      <KpiStatCards cards={kpiCards} />

      <section className="grid grid-cols-1 xl:grid-cols-[1fr_300px] gap-[18px]">
        <ActivityStackedChart
          data={timeSeriesData}
          period={chartPeriod}
          onPeriodChange={setChartPeriod}
        />
        <div className="flex flex-col gap-[18px]">
          <AlertsPanel
            completedToday={todayStats?.pesées_complétées || 0}
            inProgress={todayStats?.pesées_en_cours || 0}
            rejectedToday={todayStats?.pesées_refoulées || 0}
            stockTons={stockTons}
          />
          <QuickActionsPanel onNewWeighing={clearWeighing} />
        </div>
      </section>

      <section className="grid grid-cols-1 xl:grid-cols-2 gap-[18px]">
        <RecentOperationsTable rows={recentOps} />
        <RecentMovementsTable rows={recentMovements} />
      </section>

      <section>
        <RecentLotsTable rows={recentLots} />
      </section>
    </div>
  );
};

export default DashboardPage;
