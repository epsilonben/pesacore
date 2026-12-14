import { Link, useLocation } from 'react-router-dom'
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
