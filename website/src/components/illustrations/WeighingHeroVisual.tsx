import { AppPreview } from '@/components/illustrations/AppPreview'
import { useI18n } from '@/i18n/LanguageContext'

export function WeighingHeroVisual({ className = '' }: { className?: string }) {
  const { t } = useI18n()
  const v = t.home.heroVisual

  return (
    <div className={`relative ${className}`}>
      <AppPreview className="px-1 pt-2 sm:px-3 sm:pt-4" />

      <div className="absolute -bottom-5 left-3 right-3 z-30 rounded-xl bg-white p-4 text-core-navy shadow-[0_18px_40px_rgba(16,42,67,0.22)] sm:left-auto sm:right-5 sm:w-[280px]">
        <div className="flex items-center justify-between gap-3">
          <p className="text-[11px] font-semibold uppercase tracking-[0.14em] text-signal-teal">
            {v.ticketLabel}
          </p>
          <span className="rounded-full bg-light-mist px-2 py-0.5 text-[10px] font-semibold text-core-navy/55">
            {v.sampleNote}
          </span>
        </div>
        <dl className="mt-3 grid grid-cols-2 gap-x-3 gap-y-2 text-xs">
          <div>
            <dt className="text-core-navy/45">{v.lotLabel}</dt>
            <dd className="font-semibold">{v.lotValue}</dd>
          </div>
          <div>
            <dt className="text-core-navy/45">{v.productLabel}</dt>
            <dd className="font-semibold">{v.productValue}</dd>
          </div>
          <div className="col-span-2">
            <dt className="text-core-navy/45">{v.bridgeLabel}</dt>
            <dd className="font-semibold">{v.bridgeValue}</dd>
          </div>
        </dl>
        <div className="mt-3 grid grid-cols-3 gap-2 border-t border-core-navy/8 pt-3 text-center">
          <div>
            <p className="text-[10px] uppercase tracking-wide text-core-navy/45">{v.gross}</p>
            <p className="mt-1 text-sm font-semibold">{v.grossValue}</p>
          </div>
          <div>
            <p className="text-[10px] uppercase tracking-wide text-core-navy/45">{v.tare}</p>
            <p className="mt-1 text-sm font-semibold">{v.tareValue}</p>
          </div>
          <div className="rounded-lg bg-teal-50 py-1">
            <p className="text-[10px] uppercase tracking-wide text-signal-teal">{v.net}</p>
            <p className="mt-1 text-sm font-semibold text-core-navy">{v.netValue}</p>
          </div>
        </div>
        <p className="mt-3 text-xs font-semibold text-signal-teal">{v.status}</p>
      </div>
    </div>
  )
}
