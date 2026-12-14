import { Seo } from '@/components/ui/Seo'
import { SectionHeading } from '@/components/ui/SectionHeading'
import { Button } from '@/components/ui/Button'
import { useI18n } from '@/i18n/LanguageContext'

const EXTENDED_FR = [
  {
    title: 'Filière agricole',
    stakes: 'Suivre la réception et la pesée des productions, garder une vision claire des volumes.',
    processes: 'Réception, identification des lots, pesée, mise en magasin.',
    features: 'Pesées, lots, stocks, parcours opérationnels.',
    img: '/images/lots-warehouse.jpg',
  },
  {
    title: 'Collecte et commercialisation',
    stakes: 'Coordonner collecte, stockage et préparation à la vente.',
    processes: 'Collecte, consolidation des lots, transferts, vente.',
    features: 'Lots, stocks, transferts, ventes, documents.',
    img: '/images/hero-weighbridge.jpg',
  },
  {
    title: 'Cacao',
    stakes: 'Assurer la traçabilité des lots dans une filière exigeante.',
    processes: 'Réception, contrôle, stockage, constitution de dossiers.',
    features: 'Lots, traçabilité, stocks, exportation.',
    img: '/images/lots-warehouse.jpg',
  },
  {
    title: 'Anacarde',
    stakes: 'Structurer le suivi des volumes et des mouvements entre sites.',
    processes: 'Pesée, magasinage, transferts, préparation à l’expédition.',
    features: 'Pesées, stocks, transferts, exportation.',
    img: '/images/pesee-console.jpg',
  },
  {
    title: 'Négoce de matières premières',
    stakes: 'Piloter stocks et dossiers commerciaux avec une traçabilité continue.',
    processes: 'Réception, stockage, vente, exportation.',
    features: 'Stocks, lots, ventes, documents, pilotage.',
    img: '/images/export-port.jpg',
  },
  {
    title: 'Entrepôts et magasins',
    stakes: 'Connaître les quantités disponibles et suivre les mouvements.',
    processes: 'Entrées, sorties, transferts inter-magasins.',
    features: 'Stocks, transferts, lots.',
    img: '/images/stocks-magasin.jpg',
  },
]

const EXTENDED_EN = [
  {
    title: 'Agricultural value chain',
    stakes: 'Track intake and weighing of production, keep a clear view of volumes.',
    processes: 'Intake, lot identification, weighing, warehousing.',
    features: 'Weighing, lots, stocks, operational workflows.',
    img: '/images/lots-warehouse.jpg',
  },
  {
    title: 'Collection and trading',
    stakes: 'Coordinate collection, storage and preparation for sale.',
    processes: 'Collection, lot consolidation, transfers, sales.',
    features: 'Lots, stocks, transfers, sales, documents.',
    img: '/images/hero-weighbridge.jpg',
  },
  {
    title: 'Cocoa',
    stakes: 'Ensure lot traceability in a demanding value chain.',
    processes: 'Intake, control, storage, dossier preparation.',
    features: 'Lots, traceability, stocks, export.',
    img: '/images/lots-warehouse.jpg',
  },
  {
    title: 'Cashew',
    stakes: 'Structure volume tracking and movements between sites.',
    processes: 'Weighing, warehousing, transfers, shipment preparation.',
    features: 'Weighing, stocks, transfers, export.',
    img: '/images/pesee-console.jpg',
  },
  {
    title: 'Commodity trading',
    stakes: 'Steer stocks and commercial dossiers with continuous traceability.',
    processes: 'Intake, storage, sales, export.',
    features: 'Stocks, lots, sales, documents, steering.',
    img: '/images/export-port.jpg',
  },
  {
    title: 'Warehouses and stores',
    stakes: 'Know available quantities and track movements.',
    processes: 'Inbound, outbound, inter-warehouse transfers.',
    features: 'Stocks, transfers, lots.',
    img: '/images/stocks-magasin.jpg',
  },
]

export function SectorsPage() {
  const { t, locale } = useI18n()
  const p = t.pages.sectors
  const items = locale === 'en' ? EXTENDED_EN : EXTENDED_FR

  return (
    <>
      <Seo title={p.title} description={p.seoDesc} path="/secteurs" />
      <section className="w-full bg-light-mist section-pad">
        <div className="container-site grid items-center gap-8 lg:grid-cols-2">
          <div>
            <h1 className="heading-display">{p.h1}</h1>
            <p className="prose-muted mt-5">{p.intro}</p>
          </div>
          <img
            src="/images/export-port.jpg"
            alt=""
            className="aspect-[16/10] w-full rounded-md object-cover shadow-soft"
          />
        </div>
      </section>

      <section className="w-full section-pad">
        <div className="container-site grid gap-6 md:grid-cols-2 xl:grid-cols-3">
          {items.map((s) => (
            <article key={s.title} className="overflow-hidden rounded-md border border-core-navy/8 bg-white">
              <img src={s.img} alt="" loading="lazy" className="h-44 w-full object-cover" />
              <div className="p-6">
                <h2 className="text-xl font-semibold text-core-navy">{s.title}</h2>
                <dl className="mt-5 space-y-4">
                  <div>
                    <dt className="text-xs font-semibold uppercase tracking-wide text-signal-teal">{p.stakes}</dt>
                    <dd className="mt-1 text-sm text-core-navy/70">{s.stakes}</dd>
                  </div>
                  <div>
                    <dt className="text-xs font-semibold uppercase tracking-wide text-signal-teal">{p.processes}</dt>
                    <dd className="mt-1 text-sm text-core-navy/70">{s.processes}</dd>
                  </div>
                  <div>
                    <dt className="text-xs font-semibold uppercase tracking-wide text-signal-teal">{p.features}</dt>
                    <dd className="mt-1 text-sm text-core-navy/70">{s.features}</dd>
                  </div>
                </dl>
              </div>
            </article>
          ))}
        </div>
      </section>

      <section className="w-full pb-20">
        <div className="container-site">
          <SectionHeading title={p.otherTitle} description={p.otherDesc} />
          <div className="mt-6">
            <Button to="/demander-un-acces">{t.common.requestPresentation}</Button>
          </div>
        </div>
      </section>
    </>
  )
}
