import { Seo } from '@/components/ui/Seo'
import { SectionHeading } from '@/components/ui/SectionHeading'
import { Button } from '@/components/ui/Button'
import { MediaFrame } from '@/components/illustrations/MediaFrame'
import { useI18n } from '@/i18n/LanguageContext'

const STORIES_FR = [
  {
    title: 'Réception et identification',
    body: 'Les lots sont créés et identifiés dès l’entrée. Les informations initiales posent la base du suivi.',
    img: '/images/lots-warehouse.jpg',
  },
  {
    title: 'Pesée et parcours',
    body: 'Les opérations de pesée s’inscrivent dans un parcours multi-étapes configurable, avec validation progressive.',
    img: '/images/pesee-console.jpg',
  },
  {
    title: 'Stockage et mouvements',
    body: 'Les quantités sont suivies par magasin. Les transferts conservent la continuité de la traçabilité.',
    img: '/images/stocks-magasin.jpg',
  },
  {
    title: 'Sortie commerciale',
    body: 'Ventes et exportations s’appuient sur un ou plusieurs lots, avec documents et confirmation des sorties.',
    img: '/images/export-port.jpg',
  },
]

const STORIES_EN = [
  {
    title: 'Intake and identification',
    body: 'Lots are created and identified at intake. Initial information builds the foundation for tracking.',
    img: '/images/lots-warehouse.jpg',
  },
  {
    title: 'Weighing and workflow',
    body: 'Weighing operations follow a configurable multi-step workflow with progressive validation.',
    img: '/images/pesee-console.jpg',
  },
  {
    title: 'Storage and movements',
    body: 'Quantities are tracked by warehouse. Transfers keep traceability continuous.',
    img: '/images/stocks-magasin.jpg',
  },
  {
    title: 'Commercial outbound',
    body: 'Sales and exports rely on one or more lots, with documents and outbound confirmation.',
    img: '/images/export-port.jpg',
  },
]

export function HowItWorksPage() {
  const { t, locale } = useI18n()
  const p = t.pages.how
  const stories = locale === 'en' ? STORIES_EN : STORIES_FR

  return (
    <>
      <Seo title={p.title} description={p.seoDesc} path="/comment-ca-marche" />
      <section className="w-full bg-light-mist section-pad">
        <div className="container-site grid items-center gap-8 lg:grid-cols-2">
          <div>
            <h1 className="heading-display">{p.h1}</h1>
            <p className="prose-muted mt-5">{p.intro}</p>
          </div>
          <MediaFrame src="/images/hero-weighbridge.jpg" alt="" imgClassName="aspect-[16/10]" />
        </div>
      </section>

      <section className="w-full section-pad">
        <div className="container-site">
          <ol className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            {t.processSteps.map((step, i) => (
              <li key={step} className="flex gap-4 rounded-md border border-core-navy/8 p-5">
                <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-signal-teal text-sm font-bold text-white">
                  {i + 1}
                </span>
                <p className="font-semibold text-core-navy">{step}</p>
              </li>
            ))}
          </ol>
        </div>
      </section>

      <section className="w-full section-pad bg-light-mist/60">
        <div className="container-site">
          <SectionHeading title={p.storiesTitle} />
          <div className="mt-10 grid gap-6 md:grid-cols-2">
            {stories.map((s) => (
              <article key={s.title} className="overflow-hidden rounded-md border border-core-navy/8 bg-white">
                <img src={s.img} alt="" loading="lazy" className="h-48 w-full object-cover" />
                <div className="p-6">
                  <h2 className="text-lg font-semibold text-core-navy">{s.title}</h2>
                  <p className="mt-3 text-sm leading-relaxed text-core-navy/65">{s.body}</p>
                </div>
              </article>
            ))}
          </div>
          <div className="mt-10">
            <Button to="/demander-un-acces">{p.discuss}</Button>
          </div>
        </div>
      </section>
    </>
  )
}
