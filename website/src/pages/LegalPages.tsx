import { Link } from 'react-router-dom'
import { Seo } from '@/components/ui/Seo'
import { useI18n } from '@/i18n/LanguageContext'

function LegalShell({
  title,
  description,
  path,
  children,
}: {
  title: string
  description: string
  path: string
  children: React.ReactNode
}) {
  return (
    <>
      <Seo title={title} description={description} path={path} />
      <section className="w-full section-pad">
        <div className="container-site prose-legal max-w-4xl">
          <h1 className="heading-display">{title}</h1>
          <div className="mt-8 space-y-4 text-sm leading-relaxed text-core-navy/70">{children}</div>
        </div>
      </section>
    </>
  )
}

export function LegalNoticePage() {
  const { t } = useI18n()
  const L = t.pages.legal
  return (
    <LegalShell title={L.legalTitle} description={L.legalSeo} path="/mentions-legales">
      <p>{L.legalP1}</p>
      <p>{L.legalP2}</p>
      <p>
        {L.legalP3Before}
        <Link className="text-signal-teal hover:underline" to="/contact">
          {L.legalContact}
        </Link>
        {L.legalP3After}
      </p>
    </LegalShell>
  )
}

export function PrivacyPage() {
  const { t } = useI18n()
  const L = t.pages.legal
  return (
    <LegalShell title={L.privacyTitle} description={L.privacySeo} path="/confidentialite">
      <p>{L.privacyP1}</p>
      <p>{L.privacyP2}</p>
      <p>{L.privacyP3}</p>
      <p>{L.privacyP4}</p>
    </LegalShell>
  )
}

export function TermsPage() {
  const { t } = useI18n()
  const L = t.pages.legal
  return (
    <LegalShell title={L.termsTitle} description={L.termsSeo} path="/conditions">
      <p>{L.termsP1}</p>
      <p>{L.termsP2}</p>
      <p>{L.termsP3}</p>
    </LegalShell>
  )
}
