import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Scale,
  Package,
  Route,
  Warehouse,
  ArrowLeftRight,
  Ship,
  FolderOpen,
  LayoutDashboard,
  CheckCircle2,
  ChevronDown,
} from 'lucide-react'
import { FEATURE_IMAGES } from '@/components/illustrations/AppPreview'
import { WeighingHeroVisual } from '@/components/illustrations/WeighingHeroVisual'
import { MediaFrame } from '@/components/illustrations/MediaFrame'
import { Button } from '@/components/ui/Button'
import { Reveal } from '@/components/ui/Reveal'
import { SectionHeading } from '@/components/ui/SectionHeading'
import { SlideCarousel } from '@/components/ui/SlideCarousel'
import { useI18n } from '@/i18n/LanguageContext'
import { cn } from '@/lib/cn'

const DOMAIN_ICONS = [Scale, Package, Route, Warehouse, ArrowLeftRight, Ship, FolderOpen, LayoutDashboard]

const ZOOM_IMAGES = [
  FEATURE_IMAGES.tracabilite.src,
  FEATURE_IMAGES.lots.src,
  FEATURE_IMAGES.stocks.src,
  FEATURE_IMAGES.transferts.src,
  '/images/metier/cacao-sechage.jpg',
  FEATURE_IMAGES.documents.src,
  FEATURE_IMAGES.pilotage.src,
]

/** Photos métier des cartes domaines — scènes de pesée, lots, magasin et sorties. */
const DOMAIN_PHOTO_VISUALS: Record<string, { src: string; overlay: string; position: string }> = {
  pesees: {
    src: '/images/login-bg-weighbridge.png',
    overlay: 'from-[#102A43]/28 via-transparent to-[#13B8A6]/16',
    position: 'object-[center_72%]',
  },
  lots: {
    src: '/images/lots-warehouse.jpg',
    overlay: 'from-[#102A43]/28 via-transparent to-[#13B8A6]/16',
    position: 'object-[78%_40%]',
  },
  tracabilite: {
    src: '/images/metier/tracabilite-cacao.jpg',
    overlay: 'from-[#102A43]/22 via-transparent to-[#13B8A6]/14',
    position: 'object-[center_42%]',
  },
  stocks: {
    src: '/images/stocks-magasin.jpg',
    overlay: 'from-[#102A43]/36 via-transparent to-[#13B8A6]/18',
    position: 'object-[center_45%]',
  },
  transferts: {
    src: '/images/metier/quai-camion.jpg',
    overlay: 'from-[#102A43]/24 via-transparent to-[#13B8A6]/14',
    position: 'object-[center_38%]',
  },
  ventes: {
    src: '/images/export-port.jpg',
    overlay: 'from-[#102A43]/38 via-transparent to-[#E9A23B]/24',
    position: 'object-[center_58%]',
  },
  documents: {
    src: '/images/metier/documents-clipboard.jpg',
    overlay: 'from-[#102A43]/22 via-transparent to-[#13B8A6]/14',
    position: 'object-[center_45%]',
  },
  pilotage: {
    src: '/images/pilotage-bureau.jpg',
    overlay: 'from-[#102A43]/34 via-transparent to-[#13B8A6]/18',
    position: 'object-[28%_58%]',
  },
}

export function HeroSection() {
  const { t } = useI18n()
  return (
    <section className="relative w-full overflow-hidden bg-core-navy text-white">
      <img
        src="/images/hero-weighbridge.jpg"
        alt=""
        className="absolute inset-0 h-full w-full object-cover"
      />
      <div className="absolute inset-0 bg-gradient-to-r from-[#071827]/95 via-[#102A43]/88 to-[#102A43]/58" />
      <div className="container-site relative grid items-center gap-12 pt-5 pb-12 sm:pt-6 sm:pb-16 lg:grid-cols-[1.05fr_0.95fr] lg:gap-12 lg:pt-6 lg:pb-16">
        <div className="min-w-0">
          <h1 className="font-display text-[2.15rem] font-semibold tracking-tight sm:text-5xl lg:text-[3.4rem] lg:leading-[1.06]">
            {t.home.heroTitle}
          </h1>
          <p className="mt-4 max-w-xl text-base leading-relaxed text-white/78 sm:mt-5 sm:text-lg">
            {t.home.heroBody}
          </p>
          <ol className="mt-6 flex flex-wrap gap-2">
            {t.home.heroJourney.map((step, index) => (
              <li
                key={step}
                className="inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/10 px-3 py-1.5 text-xs font-semibold text-white"
              >
                <span className="text-signal-teal">{String(index + 1).padStart(2, '0')}</span>
                {step}
              </li>
            ))}
          </ol>
          <div className="mt-7 flex flex-wrap gap-3">
            <Button to="/plateforme">{t.common.discoverPlatform}</Button>
            <Button
              variant="secondary"
              to="/demander-un-acces"
              className="border-white/25 bg-white/10 text-white hover:bg-white/15"
            >
              {t.common.requestAccess}
            </Button>
          </div>
        </div>
        <Reveal className="min-w-0 pb-8 sm:pb-10">
          <WeighingHeroVisual />
        </Reveal>
      </div>
    </section>
  )
}

export function ProblemsSection() {
  const { t } = useI18n()
  return (
    <section className="relative w-full overflow-hidden section-pad">
      <div className="pointer-events-none absolute inset-0 bg-[linear-gradient(180deg,#fff_0%,#F3F6F5_45%,#fff_100%)]" />
      <div className="relative mx-auto w-full max-w-[1120px] px-4 sm:px-6">
        <h2 className="font-display text-[clamp(1.15rem,2.4vw,2.05rem)] font-semibold leading-tight tracking-tight text-core-navy max-sm:text-balance sm:whitespace-nowrap">
          {t.home.problemsTitle}
        </h2>
        <p className="prose-muted mt-4 max-w-[760px] text-sm sm:text-base md:text-lg">
          {t.home.problemsDesc}
        </p>
        <div className="mt-8 grid gap-4 sm:mt-10 sm:grid-cols-2 lg:grid-cols-3">
          {t.problems.map((item, i) => (
            <Reveal key={item.problem} delayMs={i * 40}>
              <article className="group relative h-full overflow-hidden rounded-xl border border-core-navy/8 bg-white p-5 shadow-[0_6px_24px_rgba(16,42,67,0.04)] transition hover:-translate-y-0.5 hover:border-signal-teal/25 hover:shadow-[0_14px_32px_rgba(16,42,67,0.08)]">
                <div className="absolute inset-y-0 left-0 w-1 bg-gradient-to-b from-signal-teal to-[#0F766E] opacity-80" />
                <p className="pl-2 text-sm font-semibold text-core-navy">{item.problem}</p>
                <p className="mt-3 pl-2 text-sm leading-relaxed text-core-navy/65">{item.answer}</p>
              </article>
            </Reveal>
          ))}
        </div>
      </div>
    </section>
  )
}

export function DomainsSection() {
  const { t } = useI18n()
  return (
    <section className="relative w-full overflow-hidden section-pad">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_top,rgba(19,184,166,0.12),transparent_50%),linear-gradient(180deg,#EEF5F3_0%,#F8FAFA_100%)]" />
      <div className="container-site relative">
        <SectionHeading title={t.home.domainsTitle} />
        <div className="mt-10 grid gap-5 md:grid-cols-2 xl:grid-cols-4">
          {t.domains.map((domain, i) => {
            const Icon = DOMAIN_ICONS[i]
            const photo = DOMAIN_PHOTO_VISUALS[domain.slug]
            return (
              <Reveal key={domain.slug} delayMs={(i % 4) * 40}>
                <article className="group flex h-full flex-col overflow-hidden rounded-xl border border-core-navy/8 bg-white shadow-[0_8px_30px_rgba(16,42,67,0.04)] transition duration-300 hover:-translate-y-1 hover:border-signal-teal/25 hover:shadow-[0_18px_40px_rgba(16,42,67,0.1)]">
                  {photo && (
                    <div className="relative h-28 overflow-hidden sm:h-32">
                      <img
                        src={photo.src}
                        alt={domain.title}
                        loading="lazy"
                        className={cn(
                          'h-full w-full object-cover transition duration-500 group-hover:scale-[1.04]',
                          photo.position,
                        )}
                      />
                      <div className={`absolute inset-0 bg-gradient-to-br ${photo.overlay}`} />
                    </div>
                  )}
                  <div className="flex flex-1 flex-col p-5">
                    <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-gradient-to-br from-teal-50 to-teal-100/80 text-signal-teal ring-1 ring-signal-teal/10">
                      <Icon className="h-5 w-5" aria-hidden />
                    </div>
                    <h3 className="mt-3 text-base font-semibold text-core-navy sm:text-lg">{domain.title}</h3>
                    <p className="mt-2 flex-1 text-sm leading-relaxed text-core-navy/65">{domain.description}</p>
                    <Link
                      to={`/fonctionnalites#${domain.slug}`}
                      className="mt-4 inline-flex items-center gap-1 text-sm font-semibold text-signal-teal transition group-hover:gap-2"
                    >
                      {t.common.seeDetails}
                      <span aria-hidden>→</span>
                    </Link>
                  </div>
                </article>
              </Reveal>
            )
          })}
        </div>
      </div>
    </section>
  )
}

export function ProcessSection() {
  const { t } = useI18n()
  return (
    <section className="relative w-full overflow-hidden section-pad">
      <div className="pointer-events-none absolute inset-0 bg-[linear-gradient(135deg,#ffffff_0%,#F3F6F5_40%,#E8F5F2_100%)]" />
      <div className="container-site relative">
        <div className="grid items-center gap-10 lg:grid-cols-2">
          <div>
            <SectionHeading title={t.home.processTitle} description={t.home.processDesc} />
            <ol className="mt-8 grid gap-3 sm:grid-cols-2">
              {t.processSteps.map((step, i) => (
                <li
                  key={step}
                  className="rounded-xl border border-core-navy/8 bg-white/90 p-4 shadow-sm backdrop-blur transition hover:border-signal-teal/25"
                >
                  <span className="inline-flex h-6 min-w-6 items-center justify-center rounded-md bg-gradient-to-br from-signal-teal to-[#0F766E] px-1.5 text-[10px] font-bold text-white">
                    {String(i + 1).padStart(2, '0')}
                  </span>
                  <p className="mt-2 text-sm font-medium leading-snug text-core-navy">{step}</p>
                </li>
              ))}
            </ol>
            <div className="mt-8">
              <Button variant="secondary" to="/comment-ca-marche">
                {t.common.seeHow}
              </Button>
            </div>
          </div>
          <div className="relative flex items-center justify-center py-4 sm:py-6">
            <figure className="w-full max-w-xl overflow-hidden rounded-md border border-core-navy/10 bg-white shadow-soft">
              <img
                src="/images/pesee-console.jpg"
                alt={t.home.processCaption}
                loading="lazy"
                decoding="async"
                className="aspect-[4/3] w-full object-cover"
              />
              <figcaption className="px-4 py-3 text-sm font-medium text-core-navy">
                {t.home.processCaption}
              </figcaption>
            </figure>
          </div>
        </div>
      </div>
    </section>
  )
}

export function FeaturesZoomSection() {
  const { t } = useI18n()
  const [active, setActive] = useState(0)
  const [paused, setPaused] = useState(false)
  const count = t.featuresZoom.length

  useEffect(() => {
    if (count < 2 || paused) return
    const id = window.setInterval(() => {
      setActive((i) => (i + 1) % count)
    }, 4500)
    return () => window.clearInterval(id)
  }, [count, paused])

  return (
    <section className="relative w-full overflow-hidden section-pad bg-core-navy text-white">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_top_right,rgba(19,184,166,0.28),transparent_45%),radial-gradient(ellipse_at_bottom_left,rgba(233,162,59,0.12),transparent_40%)]" />
      <div className="container-site relative">
        <div className="max-w-2xl">
          <h2 className="font-display text-3xl font-semibold tracking-tight sm:text-4xl">
            {t.home.featuresZoomTitle}
          </h2>
        </div>

        <div
          className="mt-10 hidden lg:grid lg:grid-cols-[280px_1fr] lg:gap-10"
          onMouseEnter={() => setPaused(true)}
          onMouseLeave={() => setPaused(false)}
          onFocusCapture={() => setPaused(true)}
          onBlurCapture={() => setPaused(false)}
        >
          <div className="space-y-2">
            {t.featuresZoom.map((f, i) => (
              <button
                key={f.title}
                type="button"
                onClick={() => setActive(i)}
                className={cn(
                  'relative w-full overflow-hidden rounded-xl border px-4 py-3 text-left transition',
                  i === active
                    ? 'border-signal-teal/40 bg-white/10 text-white'
                    : 'border-transparent text-white/55 hover:bg-white/5 hover:text-white/85',
                )}
              >
                {i === active && !paused && (
                  <span
                    key={`progress-${active}`}
                    className="absolute inset-x-0 bottom-0 h-0.5 origin-left bg-signal-teal/80"
                    style={{ animation: 'featuresZoomProgress 4.5s linear forwards' }}
                  />
                )}
                <span className="text-sm font-semibold">{f.title}</span>
              </button>
            ))}
          </div>
          <div className="overflow-hidden rounded-2xl border border-white/10 bg-white/5 p-6 backdrop-blur sm:p-8">
            {t.featuresZoom.map((f, i) => {
              if (i !== active) return null
              return (
                <div
                  key={f.title}
                  className="grid animate-[fadeIn_0.4s_ease-out] items-center gap-8 md:grid-cols-2"
                >
                  <div>
                    <h3 className="text-2xl font-semibold">{f.title}</h3>
                    <p className="mt-3 text-sm leading-relaxed text-white/70 sm:text-base">{f.body}</p>
                  </div>
                  <div className="overflow-hidden rounded-xl border border-white/10 bg-white">
                    <img
                      src={ZOOM_IMAGES[i]}
                      alt={f.title}
                      className={cn(
                        'aspect-[16/10] w-full',
                        ZOOM_IMAGES[i].includes('shot-ticket')
                          ? 'object-contain bg-[#EEF1F7]'
                          : ZOOM_IMAGES[i].includes('shot-pesee')
                            ? 'object-cover object-bottom'
                            : 'object-cover object-top',
                      )}
                    />
                  </div>
                </div>
              )
            })}
          </div>
        </div>

        <div className="mt-10 lg:hidden">
          <SlideCarousel label={t.home.featuresZoomTitle} autoMs={6000} className="[&>div:last-child_button]:bg-white/30 [&>div:last-child_button[aria-current=true]]:bg-signal-teal">
            {t.featuresZoom.map((f, i) => (
              <div
                key={f.title}
                className="mx-1 overflow-hidden rounded-2xl border border-white/10 bg-white/5 p-5 backdrop-blur"
              >
                <img
                  src={ZOOM_IMAGES[i]}
                  alt={f.title}
                  className={cn(
                    'mb-5 aspect-[16/10] w-full rounded-xl',
                    ZOOM_IMAGES[i].includes('shot-ticket')
                      ? 'object-contain bg-[#EEF1F7]'
                      : ZOOM_IMAGES[i].includes('shot-pesee')
                        ? 'object-cover object-bottom'
                        : 'object-cover object-top',
                  )}
                />
                <h3 className="text-xl font-semibold">{f.title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-white/70">{f.body}</p>
              </div>
            ))}
          </SlideCarousel>
        </div>
      </div>
    </section>
  )
}

export function OrganizationSection() {
  const { t } = useI18n()
  return (
    <section className="relative w-full overflow-hidden section-pad">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_left,rgba(19,184,166,0.1),transparent_45%)]" />
      <div className="container-site relative grid items-center gap-10 lg:grid-cols-2 lg:gap-14">
        <div className="relative">
          <div className="absolute -inset-3 rounded-2xl bg-gradient-to-tr from-signal-teal/20 to-transparent blur-sm" />
          <MediaFrame
            src="/images/metier/organisation-entrepot.jpg"
            alt=""
            className="relative"
            imgClassName="aspect-[4/3] object-cover"
          />
        </div>
        <div>
          <SectionHeading title={t.home.orgTitle} description={t.home.orgDesc} />
          <ul className="mt-8 space-y-3">
            {t.orgCapabilities.map((item) => (
              <li
                key={item}
                className="flex items-start gap-3 rounded-xl border border-core-navy/8 bg-gradient-to-r from-white to-[#F3F6F5] px-4 py-3 shadow-sm"
              >
                <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-signal-teal" aria-hidden />
                <span className="text-sm font-medium text-core-navy">{item}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  )
}

export function SectorsSection() {
  const { t } = useI18n()
  const visuals = [
    { img: '/images/metier/secteur-agricole.jpg', gradient: 'from-core-navy/70 via-core-navy/25 to-transparent' },
    { img: '/images/metier/secteur-collecte.jpg', gradient: 'from-core-navy/70 via-core-navy/25 to-transparent' },
    { img: '/images/metier/secteur-cacao.jpg', gradient: 'from-core-navy/70 via-core-navy/25 to-transparent' },
    { img: '/images/metier/anacarde.jpg', gradient: 'from-core-navy/70 via-core-navy/25 to-transparent' },
    { img: '/images/metier/secteur-entrepots.jpg', gradient: 'from-core-navy/70 via-core-navy/25 to-transparent' },
  ]

  return (
    <section className="relative w-full overflow-hidden section-pad">
      <div className="pointer-events-none absolute inset-0 bg-[linear-gradient(180deg,#F3F6F5_0%,#ffffff_50%,#EEF5F3_100%)]" />
      <div className="relative mx-auto w-full max-w-[1120px] px-4 sm:px-6">
        <h2 className="font-display text-[clamp(1.15rem,2.4vw,2.05rem)] font-semibold leading-tight tracking-tight text-core-navy max-sm:text-balance sm:whitespace-nowrap">
          {t.home.sectorsTitle}
        </h2>
        <p className="prose-muted mt-4 max-w-[760px] text-sm sm:text-base md:text-lg">
          {t.home.sectorsDesc}
        </p>

        <div className="mt-8 sm:mt-10">
          <SlideCarousel label={t.home.sectorsTitle} autoMs={5000}>
            {t.sectors.map((s, i) => {
              const visual = visuals[i % visuals.length]
              return (
                <div key={s.title} className="px-1 sm:px-8">
                  <article className="overflow-hidden rounded-2xl border border-core-navy/8 bg-white shadow-[0_10px_30px_rgba(16,42,67,0.06)]">
                    <div className="relative h-48 overflow-hidden bg-light-mist sm:h-56">
                      <img
                        src={visual.img}
                        alt=""
                        loading="lazy"
                        className={cn(
                          'absolute inset-0 h-full w-full object-cover',
                          visual.img.includes('secteur-agricole') && 'object-[center_28%]',
                        )}
                      />
                      <div className={`absolute inset-0 bg-gradient-to-t ${visual.gradient}`} />
                      <div className="absolute bottom-4 left-5 right-5">
                        <h3 className="text-xl font-semibold text-white drop-shadow">{s.title}</h3>
                      </div>
                    </div>
                    <div className="p-5 sm:p-6">
                      <p className="text-sm leading-relaxed text-core-navy/65 sm:text-base">{s.body}</p>
                    </div>
                  </article>
                </div>
              )
            })}
          </SlideCarousel>
        </div>

        <div className="mt-8">
          <Button variant="secondary" to="/secteurs">
            {t.common.exploreSectors}
          </Button>
        </div>
      </div>
    </section>
  )
}

export function BenefitsSection() {
  const { t } = useI18n()
  return (
    <section className="relative w-full overflow-hidden section-pad">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_center,rgba(19,184,166,0.08),transparent_55%)]" />
      <div className="container-site relative">
        <SectionHeading title={t.home.benefitsTitle} align="center" className="mb-10" />
        <div className="mx-auto grid max-w-5xl gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {t.benefits.map((b) => (
            <div
              key={b}
              className="flex items-center gap-3 rounded-xl border border-core-navy/8 bg-gradient-to-br from-white to-[#F3F6F5] px-4 py-3 shadow-sm"
            >
              <CheckCircle2 className="h-5 w-5 shrink-0 text-signal-teal" aria-hidden />
              <span className="text-sm font-medium text-core-navy">{b}</span>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}

export function CtaSection() {
  const { t } = useI18n()
  return (
    <section className="w-full section-pad">
      <div className="container-site">
        <div className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-[#102A43] via-[#0F5C55] to-[#13B8A6]">
          <div className="pointer-events-none absolute -right-20 -top-20 h-64 w-64 rounded-full bg-white/10 blur-3xl" />
          <div className="pointer-events-none absolute -bottom-24 -left-16 h-72 w-72 rounded-full bg-[#E9A23B]/20 blur-3xl" />
          <div className="relative px-6 py-14 text-center text-white sm:px-12 sm:py-16">
            <div className="mx-auto max-w-2xl">
              <h2 className="font-display text-3xl font-semibold tracking-tight sm:text-4xl">{t.home.ctaTitle}</h2>
              <p className="mt-4 text-sm leading-relaxed text-white/75 sm:text-base">{t.home.ctaBody}</p>
              <div className="mt-8 flex flex-wrap justify-center gap-3">
                <Button to="/demander-un-acces">{t.common.requestPresentation}</Button>
                <Button
                  variant="secondary"
                  to="/demander-un-acces"
                  className="border-white/25 bg-transparent text-white hover:bg-white/10"
                >
                  {t.common.requestAccess}
                </Button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}

export function FaqSection() {
  const { t } = useI18n()
  return (
    <section className="relative w-full overflow-hidden section-pad" id="faq">
      <div className="pointer-events-none absolute inset-0 bg-[linear-gradient(180deg,#F8FAFA_0%,#EEF5F3_100%)]" />
      <div className="container-site relative">
        <SectionHeading title={t.home.faqTitle} align="center" className="mb-10" />
        <div className="mx-auto max-w-3xl space-y-3">
          {t.faq.map((item) => (
            <details
              key={item.q}
              className="group rounded-xl border border-core-navy/8 bg-white open:shadow-md"
            >
              <summary className="flex cursor-pointer list-none items-center justify-between gap-4 px-5 py-4 text-left text-sm font-semibold text-core-navy">
                {item.q}
                <ChevronDown className="h-4 w-4 shrink-0 text-core-navy/40 transition group-open:rotate-180" />
              </summary>
              <p className="border-t border-core-navy/5 px-5 py-4 text-sm leading-relaxed text-core-navy/65">
                {item.a}
              </p>
            </details>
          ))}
        </div>
      </div>
    </section>
  )
}
