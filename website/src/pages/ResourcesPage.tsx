import { Link } from 'react-router-dom'
import { Seo } from '@/components/ui/Seo'
import { SectionHeading } from '@/components/ui/SectionHeading'
import { PageHero } from '@/components/layout/PageHero'
import { useI18n } from '@/i18n/LanguageContext'
import { ChevronDown } from 'lucide-react'

export function ResourcesPage() {
  const { t } = useI18n()
  const p = t.pages.resources

  return (
    <>
      <Seo title={p.title} description={p.seoDesc} path="/ressources" />
      <PageHero
        eyebrow={p.eyebrow}
        title={p.h1}
        intro={p.intro}
        image="/images/pesee-console.jpg"
        imageAlt={p.h1}
      />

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
