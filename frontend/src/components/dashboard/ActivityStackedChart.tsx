import { Bar } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import type { TimeSeriesData } from '@/services/statisticsService';
import { format } from 'date-fns';
import { fr } from 'date-fns/locale';
import { ChartBarIcon } from '@heroicons/react/24/outline';

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend);

type Props = {
  data: TimeSeriesData[];
  period: string;
  onPeriodChange: (v: string) => void;
};

export function ActivityStackedChart({ data, period, onPeriodChange }: Props) {
  const labels = data.map((d) => format(new Date(d.date), 'EEE dd', { locale: fr }));

  const chartData = {
    labels,
    datasets: [
      {
        label: 'Complétées',
        data: data.map((d) => d.completed),
        backgroundColor: '#13B8A6',
        borderRadius: 4,
        stack: 'ops',
        barPercentage: 0.55,
      },
      {
        label: 'En cours',
        data: data.map((d) => d.in_progress),
        backgroundColor: '#7DD3C7',
        borderRadius: 4,
        stack: 'ops',
        barPercentage: 0.55,
      },
      {
        label: 'Refoulées',
        data: data.map((d) => d.rejected),
        backgroundColor: '#C8EBE6',
        borderRadius: 4,
        stack: 'ops',
        barPercentage: 0.55,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'bottom' as const,
        labels: {
          usePointStyle: true,
          boxWidth: 8,
          padding: 16,
          color: '#5B6575',
          font: { size: 11 },
        },
      },
      tooltip: {
        backgroundColor: '#fff',
        titleColor: '#102A43',
        bodyColor: '#5B6575',
        borderColor: '#EDF0F5',
        borderWidth: 1,
        padding: 12,
        cornerRadius: 12,
        displayColors: true,
      },
    },
    scales: {
      x: {
        stacked: true,
        grid: { display: false },
        ticks: { color: '#8A94A6', font: { size: 11 } },
      },
      y: {
        stacked: true,
        beginAtZero: true,
        grid: { color: '#E5E9F0', borderDash: [4, 4] },
        ticks: { color: '#8A94A6', font: { size: 11 } },
      },
    },
  };

  return (
    <article className="dash-card h-full">
      <div className="flex items-center gap-2.5 mb-2">
        <div className="w-[34px] h-[34px] rounded-md bg-signal-teal-soft flex items-center justify-center">
          <ChartBarIcon className="h-4 w-4 text-signal-teal" />
        </div>
        <b className="text-sm text-core-navy">Activité opérationnelle</b>
        <select
          value={period}
          onChange={(e) => onPeriodChange(e.target.value)}
          className="ml-auto text-xs text-[#374151] border border-app-line rounded-md px-3 py-1.5 bg-white outline-none focus:border-signal-teal"
        >
          <option value="7">7 jours</option>
          <option value="14">14 jours</option>
          <option value="30">30 jours</option>
        </select>
      </div>
      <div className="h-[280px] mt-2">
        {data.length === 0 ? (
          <div className="h-full flex items-center justify-center text-sm text-app-muted">
            Aucune donnée sur la période
          </div>
        ) : (
          <Bar data={chartData} options={options} />
        )}
      </div>
    </article>
  );
}
