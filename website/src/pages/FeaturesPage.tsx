import { Seo } from '@/components/ui/Seo'
import { SectionHeading } from '@/components/ui/SectionHeading'
import { Button } from '@/components/ui/Button'
import { FEATURE_IMAGES } from '@/components/illustrations/AppPreview'
import { useI18n } from '@/i18n/LanguageContext'

const DETAILS_FR: Record<string, string[]> = {
  pesees: [
    'Enregistrement des opérations de pesée',
    'Support tare / brut selon le parcours',
    'Historique consultable et rattaché aux lots',
  ],
  lots: [
    'Identification unique des lots',
    'Suivi du parcours et des quantités',
    'Lien avec stocks, documents et opérations',
  ],
  tracabilite: [
    'Parcours multi-étapes configurables',
    'Validation progressive des opérations',
    'Vision du statut à chaque étape',
  ],
  stocks: [
    'Quantités disponibles par magasin',
    'Vue par lot et par produit',
    'Support aux décisions opérationnelles',
  ],
  transferts: [
    'Mouvements entre magasins et sites',
    'Traçabilité des affectations',
    'Continuité du suivi des lots',
  ],
  ventes: [
    'Dossiers de vente et d’exportation',
    'Constitution à partir de plusieurs lots',
    'Conservation des justificatifs associés',
  ],
  documents: [
    'Documents liés aux lots et opérations',
    'Centralisation des pièces utiles',
    'Accès contextualisé dans le parcours',
  ],
  pilotage: [
    'Tableaux de bord opérationnels',
    'Indicateurs disponibles sur l’activité',
    'Vision consolidée pour le suivi',
  ],
}

const DETAILS_EN: Record<string, string[]> = {
  pesees: [
    'Recording of weighing operations',
    'Tare / gross support depending on workflow',
    'Consultable history linked to lots',
  ],
  lots: [
    'Unique lot identification',
    'Journey and quantity tracking',
    'Links with stocks, documents and operations',
  ],
  tracabilite: [
    'Configurable multi-step workflows',
    'Progressive operation validation',
    'Status visibility at each step',
  ],
  stocks: [
    'Available quantities by warehouse',
    'View by lot and product',
    'Support for operational decisions',
  ],
  transferts: [
    'Movements between warehouses and sites',
    'Assignment traceability',
    'Continuous lot tracking',
  ],
  ventes: [
    'Sales and export dossiers',
    'Built from multiple lots',
    'Retention of related supporting documents',
  ],
  documents: [
    'Documents linked to lots and operations',
    'Centralization of useful files',
    'Contextual access within the workflow',
  ],
  pilotage: [
    'Operational dashboards',
    'Available activity indicators',
    'Consolidated view for monitoring',
  ],
}

export function FeaturesPage() {
  const { t, locale } = useI18n()
  const p = t.pages.features
  const details = locale === 'en' ? DETAILS_EN : DETAILS_FR

  return (
    <>
      <Seo title={p.title} description={p.seoDesc} path="/fonctionnalites" />
      <section className="w-full bg-light-mist section-pad">
        <div className="container-site grid items-center gap-8 lg:grid-cols-2">
          <div>
            <h1 className="heading-display">{p.h1}</h1>
            <p className="prose-muted mt-5 max-w-2xl">{p.intro}</p>
          </div>
          <img
            src="/images/pesee-console.jpg"
            alt=""
            className="aspect-[16/10] w-full rounded-md object-cover shadow-soft"
          />
        </div>
      </section>

      <section className="w-full section-pad">
        <div className="container-site space-y-16">
          {t.domains.map((domain, index) => {
            const image = FEATURE_IMAGES[domain.slug]
            const lines = details[domain.slug] || []
            return (
              <article
                key={domain.slug}
                id={domain.slug}
                className="scroll-mt-28 grid gap-8 border-b border-core-navy/8 pb-16 last:border-0 lg:grid-cols-2 lg:items-center"
              >
                <div className={index % 2 === 1 ? 'lg:order-2' : undefined}>
                  <SectionHeading title={domain.title} description={domain.description} />
                  <ul className="mt-6 space-y-2">
                    {lines.map((line) => (
                      <li key={line} className="flex gap-2 text-sm text-core-navy/75">
                        <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-signal-teal" />
                        {line}
                      </li>
                    ))}
                  </ul>
                </div>
                {image && (
                  <div className="overflow-hidden rounded-xl border border-core-navy/8 bg-[#EEF1F7] shadow-soft">
                    <img
                      src={image.src}
                      alt={domain.title}
                      loading="lazy"
                      className={
                        image.src.includes('/images/app/')
                          ? 'aspect-[16/10] w-full object-contain object-top'
                          : 'aspect-[16/10] w-full object-cover'
                      }
                    />
                  </div>
                )}
              </article>
            )
          })}
        </div>
      </section>

      <section className="w-full pb-20">
        <div className="container-site text-center">
          <Button to="/demander-un-acces">{t.common.discussNeeds}</Button>
        </div>
      </section>
    </>
  )
}
