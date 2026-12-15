import { useI18n } from '@/i18n/LanguageContext'

/** Aperçu principal PESACORE + 2 modals flottants (graphique à droite, tableau à gauche). */

function LineChart() {
  return (
    <svg viewBox="0 0 240 90" className="h-[5.5rem] w-full" preserveAspectRatio="none" aria-hidden>
      <defs>
        <linearGradient id="heroArea" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#13B8A6" stopOpacity="0.35" />
          <stop offset="100%" stopColor="#13B8A6" stopOpacity="0" />
        </linearGradient>
      </defs>
      <path
        d="M0 68 C30 62, 48 40, 78 46 C108 52, 126 24, 156 30 C186 36, 204 18, 240 26 L240 90 L0 90 Z"
        fill="url(#heroArea)"
      />
      <path
        d="M0 68 C30 62, 48 40, 78 46 C108 52, 126 24, 156 30 C186 36, 204 18, 240 26"
        fill="none"
        stroke="#13B8A6"
        strokeWidth="2.5"
        strokeLinecap="round"
      />
      <circle cx="156" cy="30" r="3.5" fill="#102A43" />
    </svg>
  )
}

function BarMini() {
  const bars = [42, 58, 48, 70, 54]
  return (
    <svg viewBox="0 0 120 48" className="mt-2 h-10 w-full" aria-hidden>
      {bars.map((h, i) => (
        <rect
          key={i}
          x={6 + i * 23}
          y={48 - h * 0.55}
          width="14"
          height={h * 0.55}
          rx="2"
          fill={i === 3 ? '#13B8A6' : '#102A43'}
          opacity={i === 3 ? 1 : 0.2}
        />
      ))}
    </svg>
  )
}

export function AppPreview({ className = '' }: { className?: string }) {
  const { t } = useI18n()
  const p = t.pages.preview

  const navItems = [
    { label: p.dashboard, active: true },
    { label: p.lots, active: false },
    { label: p.weighing, active: false },
    { label: p.stocks, active: false },
    { label: p.transfers, active: false },
    { label: p.sales, active: false },
  ]

  const cards = [
    { label: p.lotsInProgress, hint: p.lotsHint },
    { label: p.storeStocks, hint: p.stocksHint },
    { label: p.opsCard, hint: p.opsHint },
  ]

  const rows = [
    { step: p.stepWeighing, store: p.storeA, status: p.statusInProgress },
    { step: p.stepStorage, store: p.storeB, status: p.statusValidated },
    { step: p.stepTransfer, store: p.site2, status: p.statusInProgress },
    { step: p.stepExport, store: p.dock, status: p.statusPrepared },
  ]

  const journey = [p.reception, p.stepWeighing, p.store, p.exit]

  const recentRows = [
    { step: p.stepWeighing, status: p.statusInProgress },
    { step: p.stepStock, status: p.statusValidated },
    { step: p.stepExport, status: p.statusPrepared },
    { step: p.stepTransfer, status: p.statusInProgress },
  ]

  return (
    <div className={`relative ${className}`} aria-hidden="true">
      <div className="absolute -inset-3 bg-gradient-to-br from-signal-teal/15 via-transparent to-core-navy/10 blur-2xl sm:-inset-5" />

      <div className="relative overflow-hidden rounded-md border border-core-navy/10 bg-white shadow-soft">
        <div className="flex items-center gap-2 border-b border-core-navy/8 bg-light-mist px-3 py-2.5 sm:px-4">
          <span className="h-2.5 w-2.5 rounded-full bg-core-navy/15" />
          <span className="h-2.5 w-2.5 rounded-full bg-core-navy/15" />
          <span className="h-2.5 w-2.5 rounded-full bg-core-navy/15" />
          <div className="ml-2 flex min-w-0 flex-1 items-center gap-2 rounded-sm border border-core-navy/8 bg-white px-2.5 py-1">
            <img src="/images/logo-pesacore-icon.png" alt="" className="h-4 w-4 object-contain" />
            <span className="truncate text-[11px] font-medium text-core-navy/55">{p.workspace}</span>
          </div>
        </div>

        <div className="grid grid-cols-[56px_1fr] sm:grid-cols-[72px_1fr] md:grid-cols-[200px_1fr]">
          <aside className="border-r border-core-navy/8 bg-core-navy px-2 py-3 sm:px-3 sm:py-4">
            <div className="mb-4 flex items-center gap-2 px-1">
              <img
                src="/images/logo-pesacore-icon.png"
                alt=""
                className="h-8 w-8 rounded-sm bg-white object-contain p-0.5"
              />
              <div className="hidden md:block">
                <p className="text-[11px] font-bold tracking-wide text-white">
                  PESA<span className="text-signal-teal">CORE</span>
                </p>
                <p className="text-[9px] text-white/45">{p.operations}</p>
              </div>
            </div>
            <nav className="space-y-1">
              {navItems.map((item) => (
                <div
                  key={item.label}
                  className={`rounded-sm px-2 py-2 text-[10px] font-medium sm:text-[11px] ${
                    item.active ? 'bg-signal-teal text-white' : 'text-white/55'
                  }`}
                >
                  <span className="hidden md:inline">{item.label}</span>
                  <span className="mx-auto block h-1.5 w-1.5 rounded-full bg-current md:hidden" />
                </div>
              ))}
            </nav>
          </aside>

          <div className="min-w-0 bg-light-mist/40 p-3 sm:p-4 md:p-5">
            <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
              <div>
                <p className="text-[10px] font-semibold uppercase tracking-wide text-signal-teal">
                  {p.dashboard}
                </p>
                <p className="text-sm font-semibold text-core-navy sm:text-base">{p.operationalView}</p>
              </div>
              <div className="rounded-sm bg-signal-teal px-3 py-1.5 text-[10px] font-semibold text-white sm:text-xs">
                {p.newOperation}
              </div>
            </div>

            <div className="mb-4 grid gap-2 sm:grid-cols-3">
              {cards.map((card) => (
                <div key={card.label} className="rounded-md border border-core-navy/8 bg-white p-3">
                  <p className="text-[10px] font-medium uppercase tracking-wide text-core-navy/45">
                    {card.label}
                  </p>
                  <div className="mt-2 h-2.5 w-16 rounded-sm bg-core-navy/15" />
                  <p className="mt-2 text-[10px] text-core-navy/45">{card.hint}</p>
                  <div className="mt-2 h-1 w-full rounded-full bg-core-navy/8">
                    <div className="h-1 w-3/5 rounded-full bg-signal-teal" />
                  </div>
                </div>
              ))}
            </div>

            <div className="overflow-hidden rounded-md border border-core-navy/8 bg-white">
              <div className="grid grid-cols-4 gap-2 border-b border-core-navy/5 bg-light-mist/70 px-3 py-2 text-[9px] font-semibold uppercase tracking-wide text-core-navy/40 sm:text-[10px]">
                <span>{p.colLot}</span>
                <span>{p.colStep}</span>
                <span className="hidden sm:inline">{p.colStore}</span>
                <span>{p.colStatus}</span>
              </div>
              {rows.map((row, i) => (
                <div
                  key={row.step + i}
                  className="grid grid-cols-4 items-center gap-2 border-b border-core-navy/5 px-3 py-2.5 last:border-0"
                >
                  <div className="h-2 w-12 rounded-sm bg-core-navy/20 sm:w-16" />
                  <span className="truncate text-[10px] text-core-navy/70 sm:text-[11px]">{row.step}</span>
                  <span className="hidden truncate text-[10px] text-core-navy/55 sm:inline">{row.store}</span>
                  <span className="inline-flex w-fit rounded-sm bg-teal-50 px-1.5 py-0.5 text-[9px] font-semibold text-signal-teal sm:text-[10px]">
                    {row.status}
                  </span>
                </div>
              ))}
            </div>

            <div className="mt-3 hidden gap-2 sm:grid sm:grid-cols-2">
              <div className="rounded-md border border-core-navy/8 bg-white p-3">
                <p className="text-[10px] font-semibold text-core-navy">{p.multiStep}</p>
                <div className="mt-3 flex flex-wrap items-center gap-1.5">
                  {journey.map((s, i) => (
                    <div key={s} className="flex items-center gap-1.5">
                      <span
                        className={`h-2 w-2 rounded-full ${i < 3 ? 'bg-signal-teal' : 'bg-core-navy/20'}`}
                      />
                      <span className="text-[9px] text-core-navy/55">{s}</span>
                      {i < 3 && <span className="h-px w-3 bg-core-navy/15" />}
                    </div>
                  ))}
                </div>
              </div>
              <div className="rounded-md border border-core-navy/8 bg-white p-3">
                <p className="text-[10px] font-semibold text-core-navy">{p.linkedDocs}</p>
                <div className="mt-3 space-y-1.5">
                  <div className="h-2 w-3/4 rounded-sm bg-core-navy/10" />
                  <div className="h-2 w-1/2 rounded-sm bg-core-navy/10" />
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="absolute -left-2 bottom-6 z-20 w-[46%] max-w-[220px] sm:-left-4 sm:bottom-8 sm:w-[42%] sm:max-w-[240px] md:-left-6 lg:-left-8">
        <div className="overflow-hidden rounded-md border border-core-navy/10 bg-white shadow-soft ring-1 ring-core-navy/5">
          <div className="flex items-center justify-between border-b border-core-navy/8 bg-light-mist px-2.5 py-2">
            <p className="text-[10px] font-semibold text-core-navy">{p.recentLots}</p>
            <span className="h-1.5 w-1.5 rounded-full bg-signal-teal" />
          </div>
          <div className="p-2">
            <div className="grid grid-cols-3 gap-1 border-b border-core-navy/5 pb-1.5 text-[8px] font-semibold uppercase tracking-wide text-core-navy/40">
              <span>{p.colLot}</span>
              <span>{p.colStep}</span>
              <span>{p.colStatus}</span>
            </div>
            {recentRows.map((row) => (
              <div
                key={row.step}
                className="grid grid-cols-3 items-center gap-1 border-b border-core-navy/5 py-1.5 last:border-0"
              >
                <div className="h-1.5 w-8 rounded-sm bg-core-navy/15" />
                <span className="truncate text-[9px] text-core-navy/65">{row.step}</span>
                <span className="truncate rounded-sm bg-teal-50 px-1 py-0.5 text-[8px] font-semibold text-signal-teal">
                  {row.status}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="absolute -right-2 top-10 z-20 w-[48%] max-w-[250px] sm:-right-4 sm:top-12 sm:w-[44%] sm:max-w-[280px] md:-right-6 lg:-right-8">
        <div className="overflow-hidden rounded-md border border-core-navy/10 bg-white shadow-soft ring-1 ring-core-navy/5">
          <div className="flex items-center justify-between border-b border-core-navy/8 bg-light-mist px-2.5 py-2">
            <div>
              <p className="text-[10px] font-semibold text-core-navy">{p.activityTitle}</p>
              <p className="text-[9px] text-core-navy/45">{p.last7Days}</p>
            </div>
            <span className="rounded-sm bg-teal-50 px-1.5 py-0.5 text-[8px] font-semibold text-signal-teal">
              Live
            </span>
          </div>
          <div className="p-2.5">
            <LineChart />
            <BarMini />
          </div>
        </div>
      </div>
    </div>
  )
}

/** Visuels uniques par domaine (pas de doublon). */
export const FEATURE_IMAGES: Record<string, { src: string; alt: string }> = {
  pesees: { src: '/images/pesee-console.jpg', alt: 'Console de pesée industrielle' },
  lots: { src: '/images/app/shot-historique.webp', alt: 'Historique et lots' },
  tracabilite: { src: '/images/app/shot-pesee.webp', alt: 'Parcours de traçabilité' },
  stocks: { src: '/images/app/shot-stocks.webp', alt: 'Gestion des stocks' },
  transferts: { src: '/images/app/shot-mouvements.webp', alt: 'Mouvements de stock' },
  ventes: { src: '/images/export-port.jpg', alt: 'Préparation à l’exportation' },
  documents: { src: '/images/app/shot-ticket-pesee.webp', alt: 'Ticket et documents de pesée' },
  pilotage: { src: '/images/app/shot-dashboard.webp', alt: 'Tableau de bord opérationnel' },
}
