import { Seo } from '@/components/ui/Seo'
import { Button } from '@/components/ui/Button'
import { useI18n } from '@/i18n/LanguageContext'

export function AboutPage() {
  const { t } = useI18n()
  const p = t.pages.about

  return (
    <>
      <Seo title={p.title} description={p.seoDesc} path="/a-propos" />
      <section className="w-full bg-light-mist section-pad">
        <div className="container-site grid items-center gap-8 lg:grid-cols-2">
          <div>
            <h1 className="heading-display">{p.h1}</h1>
            <p className="prose-muted mt-5">{p.intro}</p>
          </div>
          <img
            src="/images/pilotage-bureau.jpg"
            alt=""
            className="aspect-[16/10] w-full rounded-md object-cover shadow-soft"
          />
        </div>
      </section>

      <section className="w-full section-pad">
        <div className="container-site grid gap-6 md:grid-cols-3">
          {[
            { title: p.vision, d: p.visionBody, img: '/images/hero-weighbridge.jpg' },
            { title: p.positioning, d: p.positioningBody, img: '/images/stocks-magasin.jpg' },
            { title: p.approach, d: p.approachBody, img: '/images/lots-warehouse.jpg' },
          ].map((b) => (
            <article key={b.title} className="overflow-hidden rounded-md border border-core-navy/8">
              <img src={b.img} alt="" loading="lazy" className="h-40 w-full object-cover" />
              <div className="p-6">
                <h2 className="text-lg font-semibold text-core-navy">{b.title}</h2>
                <p className="mt-3 text-sm leading-relaxed text-core-navy/65">{b.d}</p>
              </div>
            </article>
          ))}
        </div>
        <div className="container-site mt-12">
          <p className="max-w-2xl text-sm text-core-navy/60">{p.legalNote}</p>
          <div className="mt-6 flex flex-wrap gap-3">
            <Button to="/demander-un-acces">{t.common.requestAccess}</Button>
            <Button variant="secondary" to="/contact">
              {t.common.contactUs}
            </Button>
          </div>
        </div>
      </section>
    </>
  )
}
