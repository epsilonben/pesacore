import { Seo } from '@/components/ui/Seo'
import { SectionHeading } from '@/components/ui/SectionHeading'
import { Button } from '@/components/ui/Button'
import { AppPreview, FEATURE_IMAGES } from '@/components/illustrations/AppPreview'
import { useI18n } from '@/i18n/LanguageContext'

export function PlatformPage() {
  const { t } = useI18n()
  const p = t.pages.platform

  return (
    <>
      <Seo title={p.title} description={p.seoDesc} path="/plateforme" />
      <section className="relative w-full overflow-hidden bg-light-mist">
        <div className="container-site relative grid items-start gap-8 pt-5 pb-14 sm:gap-10 sm:pt-6 sm:pb-20 lg:grid-cols-2 lg:gap-12 lg:pt-6 lg:pb-24">
          <div className="min-w-0">
            <h1 className="font-display text-[2.15rem] font-semibold tracking-tight text-core-navy sm:text-4xl md:text-5xl lg:text-[3.35rem] lg:leading-[1.08]">
              {p.h1}
            </h1>
            <p className="prose-muted mt-4 max-w-xl text-base sm:mt-5 sm:text-lg">{p.intro}</p>
            <div className="mt-6 flex flex-wrap gap-3 sm:mt-8">
              <Button to="/demander-un-acces">{t.common.requestAccess}</Button>
              <Button variant="secondary" to="/fonctionnalites">
                {t.nav.features}
              </Button>
            </div>
          </div>
          <div className="min-w-0 px-2 pb-6 pt-2 sm:px-4 sm:pb-8 sm:pt-4 lg:pt-12">
            <AppPreview />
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
