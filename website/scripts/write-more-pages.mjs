import fs from 'fs'

fs.writeFileSync(
  'src/pages/AccessConfirmationPage.tsx',
  `import { Link, useLocation } from 'react-router-dom'
import { Seo } from '@/components/ui/Seo'
import { Button } from '@/components/ui/Button'
import { useI18n } from '@/i18n/LanguageContext'

export function AccessConfirmationPage() {
  const { t } = useI18n()
  const a = t.pages.access
  const location = useLocation()
  const reference = (location.state as { reference?: string } | null)?.reference

  return (
    <>
      <Seo title={a.confirmTitle} description={a.confirmSeo} path="/demander-un-acces/confirmation" />
      <section className="section-pad">
        <div className="container-site max-w-xl text-center">
          <h1 className="heading-display">{a.confirmH1}</h1>
          {reference && (
            <p className="mt-6 rounded-md border border-signal-teal/30 bg-teal-50 px-4 py-3 text-sm font-semibold text-core-navy">
              {a.confirmRef} : {reference}
            </p>
          )}
          <p className="prose-muted mt-6">{a.confirmBody}</p>
          <ol className="mx-auto mt-8 max-w-md space-y-3 text-left text-sm text-core-navy/70">
            <li>{a.next1}</li>
            <li>{a.next2}</li>
            <li>{a.next3}</li>
          </ol>
          <div className="mt-10 flex flex-wrap justify-center gap-3">
            <Button to="/">{t.common.backHome}</Button>
            <Button variant="secondary" to="/ressources">
              {t.common.seeFaq}
            </Button>
          </div>
          {!reference && (
            <p className="mt-6 text-sm text-core-navy/50">
              {a.noRef}{' '}
              <Link to="/demander-un-acces" className="text-signal-teal hover:underline">
                {a.submitAgain}
              </Link>
            </p>
          )}
        </div>
      </section>
    </>
  )
}
`,
)

fs.writeFileSync(
  'src/pages/ResourcesPage.tsx',
  `import { Link } from 'react-router-dom'
import { Seo } from '@/components/ui/Seo'
import { SectionHeading } from '@/components/ui/SectionHeading'
import { useI18n } from '@/i18n/LanguageContext'
import { ChevronDown } from 'lucide-react'

export function ResourcesPage() {
  const { t } = useI18n()
  const p = t.pages.resources

  return (
    <>
      <Seo title={p.title} description={p.seoDesc} path="/ressources" />
      <section className="w-full bg-light-mist section-pad">
        <div className="container-site grid items-center gap-8 lg:grid-cols-2">
          <div>
            <h1 className="heading-display">{p.h1}</h1>
            <p className="prose-muted mt-5">{p.intro}</p>
          </div>
          <img
            src="/images/lots-warehouse.jpg"
            alt=""
            className="aspect-[16/10] w-full rounded-md object-cover shadow-soft"
          />
        </div>
      </section>

      <section className="w-full section-pad">
        <div className="container-site grid gap-10 lg:grid-cols-[1fr_280px] xl:grid-cols-[1fr_320px]">
          <div>
            <SectionHeading title={p.faq} className="mb-8" />
            <div className="space-y-3">
              {t.faq.map((item) => (
                <details key={item.q} className="group rounded-md border border-core-navy/8 open:bg-light-mist/40">
                  <summary className="flex cursor-pointer list-none items-center justify-between gap-4 px-5 py-4 text-sm font-semibold">
                    {item.q}
                    <ChevronDown className="h-4 w-4 shrink-0 text-core-navy/40 transition group-open:rotate-180" />
                  </summary>
                  <p className="border-t border-core-navy/5 px-5 py-4 text-sm text-core-navy/65">{item.a}</p>
                </details>
              ))}
            </div>
          </div>
          <aside className="h-fit rounded-md border border-core-navy/8 p-5">
            <p className="text-sm font-semibold text-core-navy">{p.goFurther}</p>
            <ul className="mt-4 space-y-2 text-sm">
              <li>
                <Link className="text-signal-teal hover:underline" to="/plateforme">
                  {t.nav.platform}
                </Link>
              </li>
              <li>
                <Link className="text-signal-teal hover:underline" to="/fonctionnalites">
                  {t.nav.features}
                </Link>
              </li>
              <li>
                <Link className="text-signal-teal hover:underline" to="/comment-ca-marche">
                  {t.nav.howItWorks}
                </Link>
              </li>
              <li>
                <Link className="text-signal-teal hover:underline" to="/demander-un-acces">
                  {t.nav.requestAccess}
                </Link>
              </li>
              <li>
                <Link className="text-signal-teal hover:underline" to="/contact">
                  {t.nav.contact}
                </Link>
              </li>
            </ul>
          </aside>
        </div>
      </section>
    </>
  )
}
`,
)

fs.writeFileSync(
  'src/pages/AboutPage.tsx',
  `import { Seo } from '@/components/ui/Seo'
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
`,
)

console.log('pages written')
