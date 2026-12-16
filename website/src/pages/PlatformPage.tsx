import { Seo } from '@/components/ui/Seo'
import { SectionHeading } from '@/components/ui/SectionHeading'
import { Button } from '@/components/ui/Button'
import { FEATURE_IMAGES } from '@/components/illustrations/AppPreview'
import { WeighingHeroVisual } from '@/components/illustrations/WeighingHeroVisual'
import { useI18n } from '@/i18n/LanguageContext'

export function PlatformPage() {
  const { t } = useI18n()
  const p = t.pages.platform

  return (
    <>
      <Seo title={p.title} description={p.seoDesc} path="/plateforme" />
      <section className="relative w-full overflow-hidden bg-core-navy text-white">
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top_right,rgba(19,184,166,0.28),transparent_46%)]" />
        <div className="container-site relative grid items-center gap-10 py-12 sm:py-16 lg:grid-cols-2 lg:gap-12">
          <div className="min-w-0">
            <p className="text-xs font-semibold uppercase tracking-[0.16em] text-signal-teal">{p.eyebrow}</p>
            <h1 className="mt-4 font-display text-[2.15rem] font-semibold tracking-tight sm:text-4xl md:text-5xl lg:leading-[1.08]">
              {p.h1}
            </h1>
            <p className="mt-4 max-w-xl text-base leading-relaxed text-white/78 sm:mt-5 sm:text-lg">{p.intro}</p>
            <div className="mt-6 flex flex-wrap gap-3 sm:mt-8">
              <Button to="/demander-un-acces">{t.common.requestAccess}</Button>
              <Button
                variant="secondary"
                to="/fonctionnalites"
                className="border-white/25 bg-white/10 text-white hover:bg-white/15"
              >
                {t.nav.features}
              </Button>
            </div>
          </div>
          <div className="min-w-0 pb-8">
            <WeighingHeroVisual />
          </div>
        </div>
      </section>

      <section className="w-full section-pad">
        <div className="container-site">
          <SectionHeading title={p.principlesTitle} description={p.principlesDesc} />
          <div className="mt-10 grid gap-6 md:grid-cols-3">
            {[
              { t: p.p1t, d: p.p1d, img: '/images/hero-weighbridge.jpg' },
              { t: p.p2t, d: p.p2d, img: '/images/pilotage-bureau.jpg' },
              { t: p.p3t, d: p.p3d, img: '/images/stocks-magasin.jpg' },
            ].map((item) => (
              <article key={item.t} className="overflow-hidden rounded-md border border-core-navy/8">
                <img src={item.img} alt="" loading="lazy" className="h-40 w-full object-cover" />
                <div className="p-6">
                  <h2 className="text-lg font-semibold text-core-navy">{item.t}</h2>
                  <p className="mt-2 text-sm leading-relaxed text-core-navy/65">{item.d}</p>
                </div>
              </article>
            ))}
          </div>
        </div>
      </section>

      <section className="w-full section-pad bg-light-mist/60">
        <div className="container-site">
          <SectionHeading title={p.componentsTitle} />
          <ul className="mt-10 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            {t.domains.map((d) => {
              const image = FEATURE_IMAGES[d.slug]
              return (
                <li key={d.slug} className="overflow-hidden rounded-md border border-core-navy/8 bg-white">
                  {image && (
                    <img src={image.src} alt="" loading="lazy" className="h-28 w-full object-cover" />
                  )}
                  <div className="px-5 py-4">
                    <p className="font-semibold text-core-navy">{d.title}</p>
                    <p className="mt-1 text-sm text-core-navy/65">{d.description}</p>
                  </div>
                </li>
              )
            })}
          </ul>
        </div>
      </section>
    </>
  )
}
