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
import { AppPreview, FEATURE_IMAGES } from '@/components/illustrations/AppPreview'
import { MediaFrame } from '@/components/illustrations/MediaFrame'
import { Button } from '@/components/ui/Button'
import { Reveal } from '@/components/ui/Reveal'
import { SectionHeading } from '@/components/ui/SectionHeading'
import { useI18n } from '@/i18n/LanguageContext'

const DOMAIN_ICONS = [Scale, Package, Route, Warehouse, ArrowLeftRight, Ship, FolderOpen, LayoutDashboard]

const FEATURE_ZOOM_IMAGES = [
  FEATURE_IMAGES.pesees,
  FEATURE_IMAGES.lots,
  FEATURE_IMAGES.stocks,
  FEATURE_IMAGES.transferts,
  FEATURE_IMAGES.ventes,
  FEATURE_IMAGES.documents,
  FEATURE_IMAGES.pilotage,
]

export function HeroSection() {
  const { t } = useI18n()
  return (
    <section className="relative w-full overflow-hidden bg-light-mist">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_top_right,rgba(19,184,166,0.18),transparent_55%),radial-gradient(ellipse_at_bottom_left,rgba(16,42,67,0.08),transparent_50%)]" />
      <div className="container-site relative grid items-start gap-8 pt-5 pb-14 sm:gap-10 sm:pt-6 sm:pb-20 lg:grid-cols-2 lg:gap-10 lg:pt-6 lg:pb-24 xl:gap-12">
        <div className="min-w-0">
          <h1 className="font-display text-[2.4rem] font-semibold tracking-tight text-core-navy sm:text-5xl md:text-[3.25rem] lg:text-[3.75rem] lg:leading-[1.06]">
            {t.home.heroTitle}
          </h1>
          <p className="prose-muted mt-4 max-w-xl text-lg sm:mt-5 sm:text-xl">{t.home.heroBody}</p>
          <div className="mt-6 flex flex-wrap gap-3 sm:mt-8">
            <Button to="/plateforme">{t.common.discoverPlatform}</Button>
            <Button variant="secondary" to="/demander-un-acces">
              {t.common.requestAccess}
            </Button>
          </div>
        </div>
        <Reveal className="min-w-0 px-2 pt-2 sm:px-4 sm:pt-4 lg:px-6 lg:pt-12">
          <AppPreview />
        </Reveal>
      </div>
    </section>
  )
}

export function ProblemsSection() {
  const { t } = useI18n()
  return (
    <section className="w-full section-pad">
      <div className="container-site">
        <SectionHeading title={t.home.problemsTitle} description={t.home.problemsDesc} />
        <div className="mt-10 grid gap-4 sm:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-4">
          {t.problems.map((item, i) => (
            <Reveal key={item.problem} delayMs={i * 40}>
              <article className="h-full rounded-md border border-core-navy/8 bg-white p-5 transition hover:border-signal-teal/30">
                <p className="text-sm font-semibold text-core-navy">{item.problem}</p>
                <p className="mt-3 text-sm leading-relaxed text-core-navy/65">{item.answer}</p>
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
    <section className="w-full section-pad bg-light-mist/60">
      <div className="container-site">
        <SectionHeading title={t.home.domainsTitle} />
        <div className="mt-10 grid gap-5 md:grid-cols-2 xl:grid-cols-4">
          {t.domains.map((domain, i) => {
            const Icon = DOMAIN_ICONS[i]
            const image = FEATURE_IMAGES[domain.slug]
            return (
              <Reveal key={domain.slug} delayMs={(i % 4) * 40}>
                <article className="flex h-full flex-col overflow-hidden rounded-md border border-core-navy/8 bg-white">
                  {image && (
                    <img
                      src={image.src}
                      alt={domain.title}
                      loading="lazy"
                      className="h-36 w-full object-cover object-top sm:h-40"
                    />
                  )}
                  <div className="flex flex-1 flex-col p-5">
                    <div className="flex h-10 w-10 items-center justify-center rounded-md bg-teal-50 text-signal-teal">
                      <Icon className="h-5 w-5" aria-hidden />
                    </div>
                    <h3 className="mt-3 text-base font-semibold text-core-navy sm:text-lg">{domain.title}</h3>
                    <p className="mt-2 flex-1 text-sm leading-relaxed text-core-navy/65">{domain.description}</p>
                    <Link
                      to={`/fonctionnalites#${domain.slug}`}
                      className="mt-3 inline-flex text-sm font-semibold text-signal-teal hover:underline"
                    >
                      {t.common.seeDetails}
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
    <section className="w-full section-pad">
      <div className="container-site">
        <div className="grid items-center gap-10 lg:grid-cols-2">
          <div>
            <SectionHeading title={t.home.processTitle} description={t.home.processDesc} />
            <ol className="mt-8 grid gap-3 sm:grid-cols-2">
              {t.processSteps.map((step, i) => (
                <li key={step} className="rounded-md border border-core-navy/8 bg-white p-4">
                  <span className="text-xs font-bold text-signal-teal">{String(i + 1).padStart(2, '0')}</span>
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
          <MediaFrame
            src="/images/app/shot-dashboard.webp"
            alt=""
            imgClassName="aspect-[4/5] sm:aspect-[4/3] lg:aspect-[4/5] xl:aspect-[4/3] object-cover object-top bg-[#EEF1F7]"
          />
        </div>
      </div>
    </section>
  )
}

export function FeaturesZoomSection() {
  const { t } = useI18n()
  return (
    <section className="w-full section-pad bg-core-navy text-white">
      <div className="container-site">
        <div className="max-w-2xl">
          <h2 className="font-display text-3xl font-semibold tracking-tight sm:text-4xl">
            {t.home.featuresZoomTitle}
          </h2>
        </div>
        <div className="mt-12 space-y-14">
          {t.featuresZoom.map((f, i) => {
            const image = FEATURE_ZOOM_IMAGES[i]
            return (
              <Reveal key={f.title}>
                <div
                  className={`grid items-center gap-8 lg:grid-cols-2 ${i % 2 === 1 ? 'lg:[&>*:first-child]:order-2' : ''}`}
                >
                  <div>
                    <h3 className="text-xl font-semibold sm:text-2xl">{f.title}</h3>
                    <p className="mt-3 text-sm leading-relaxed text-white/70 sm:text-base">{f.body}</p>
                  </div>
                  <div className="overflow-hidden rounded-md border border-white/10 bg-white/5">
                    <img
                      src={image.src}
                      alt={f.title}
                      loading="lazy"
                      className="aspect-[16/10] w-full object-cover"
                    />
                  </div>
                </div>
              </Reveal>
            )
          })}
        </div>
      </div>
    </section>
  )
}

export function OrganizationSection() {
  const { t } = useI18n()
  return (
    <section className="w-full section-pad">
      <div className="container-site grid items-center gap-10 lg:grid-cols-2 lg:gap-14">
        <MediaFrame src="/images/stocks-magasin.jpg" alt="" imgClassName="aspect-[4/3]" />
        <div>
          <SectionHeading title={t.home.orgTitle} description={t.home.orgDesc} />
          <ul className="mt-8 space-y-3">
            {t.orgCapabilities.map((item) => (
              <li
                key={item}
                className="flex items-start gap-3 rounded-md border border-core-navy/8 bg-light-mist/50 px-4 py-3"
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
  const imgs = [
    '/images/lots-warehouse.jpg',
    '/images/hero-weighbridge.jpg',
    '/images/pesee-console.jpg',
    '/images/export-port.jpg',
    '/images/stocks-magasin.jpg',
  ]
  return (
    <section className="w-full section-pad bg-light-mist/70">
      <div className="container-site">
        <SectionHeading title={t.home.sectorsTitle} description={t.home.sectorsDesc} />
        <div className="mt-10 grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {t.sectors.map((s, i) => (
            <article key={s.title} className="overflow-hidden rounded-md border border-core-navy/8 bg-white">
              <img src={imgs[i % imgs.length]} alt="" loading="lazy" className="h-40 w-full object-cover" />
              <div className="p-5">
                <h3 className="font-semibold text-core-navy">{s.title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-core-navy/65">{s.body}</p>
              </div>
            </article>
          ))}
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
    <section className="w-full section-pad">
      <div className="container-site">
        <SectionHeading title={t.home.benefitsTitle} align="center" className="mb-10" />
        <div className="mx-auto grid max-w-5xl gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {t.benefits.map((b) => (
            <div key={b} className="flex items-center gap-3 rounded-md border border-core-navy/8 px-4 py-3">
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
        <div className="relative overflow-hidden rounded-md">
          <img
            src="/images/hero-weighbridge.jpg"
            alt=""
            className="absolute inset-0 h-full w-full object-cover"
            loading="lazy"
          />
          <div className="absolute inset-0 bg-core-navy/85" />
          <div className="relative px-6 py-14 text-center text-white sm:px-12 sm:py-16">
            <div className="mx-auto max-w-2xl">
              <h2 className="font-display text-3xl font-semibold tracking-tight sm:text-4xl">{t.home.ctaTitle}</h2>
              <p className="mt-4 text-sm leading-relaxed text-white/70 sm:text-base">{t.home.ctaBody}</p>
              <div className="mt-8 flex flex-wrap justify-center gap-3">
                <Button to="/demander-un-acces">{t.common.requestPresentation}</Button>
                <Button
                  variant="secondary"
                  to="/demander-un-acces"
                  className="border-white/20 bg-transparent text-white hover:bg-white/10"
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
    <section className="w-full section-pad bg-light-mist/50" id="faq">
      <div className="container-site">
        <SectionHeading title={t.home.faqTitle} align="center" className="mb-10" />
        <div className="mx-auto max-w-3xl space-y-3">
          {t.faq.map((item) => (
            <details
              key={item.q}
              className="group rounded-md border border-core-navy/8 bg-white open:shadow-sm"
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
