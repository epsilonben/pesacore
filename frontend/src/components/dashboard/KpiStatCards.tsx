import {
  ArrowDownTrayIcon,
  ArrowUpTrayIcon,
  ExclamationTriangleIcon,
} from '@heroicons/react/24/outline';

export type KpiSegment = { label: string; value: number; color: string };

export type KpiCard = {
  title: string;
  total: number;
  trendLabel: string;
  trendUp?: boolean;
  icon: 'in' | 'out' | 'alert';
  segments: KpiSegment[];
};

const ICONS = {
  in: ArrowDownTrayIcon,
  out: ArrowUpTrayIcon,
  alert: ExclamationTriangleIcon,
};

function formatNum(n: number) {
  return new Intl.NumberFormat('fr-FR').format(Math.round(n));
}

export function KpiStatCards({ cards }: { cards: KpiCard[] }) {
  return (
    <section className="grid grid-cols-1 md:grid-cols-3 gap-4 xl:gap-[18px]">
      {cards.map((card) => {
        const Icon = ICONS[card.icon];
        const sum = card.segments.reduce((a, s) => a + s.value, 0) || 1;
        return (
          <article key={card.title} className="dash-card">
            <div className="flex items-center gap-2.5">
              <div className="w-[34px] h-[34px] rounded-md bg-signal-teal-soft flex items-center justify-center">
                <Icon className="h-4 w-4 text-signal-teal" />
              </div>
              <b className="text-sm text-core-navy">{card.title}</b>
              <span className="ml-auto text-xs text-[#374151] border border-app-line rounded-md px-3 py-1.5">
                Période
              </span>
            </div>

            <div className="mt-3 flex items-end justify-between gap-3">
              <p className="text-[28px] font-extrabold text-core-navy leading-none">
                {formatNum(card.total)}
              </p>
              <span
                className={`text-[11px] font-medium ${
                  card.trendUp === false ? 'text-red-500' : 'text-brand-green'
                }`}
              >
                {card.trendLabel}
              </span>
            </div>

            <div className="flex gap-1.5 h-2 mt-3 mb-3.5">
              {card.segments.map((s) => (
                <i
                  key={s.label}
                  className="block h-full rounded-md"
                  style={{
                    width: `${Math.max(4, (s.value / sum) * 100)}%`,
                    background: s.color,
                  }}
                />
              ))}
            </div>

            <div className="grid grid-cols-2 gap-x-4 gap-y-2 text-xs text-[#4B5563]">
              {card.segments.map((s) => (
                <div key={s.label} className="flex items-center gap-1.5 min-w-0">
                  <span
                    className="w-2.5 h-2.5 rounded-[3px] shrink-0"
                    style={{ background: s.color }}
                  />
                  <span className="truncate">{s.label}</span>
                  <span className="ml-auto font-bold text-core-navy">{formatNum(s.value)}</span>
                </div>
              ))}
            </div>
          </article>
        );
      })}
    </section>
  );
}
