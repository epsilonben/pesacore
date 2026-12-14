import { Seo } from '@/components/ui/Seo'
import { Button } from '@/components/ui/Button'
import { useI18n } from '@/i18n/LanguageContext'

export function NotFoundPage() {
  const { t } = useI18n()
  const p = t.pages.notFound

  return (
    <>
      <Seo title={p.title} description={p.desc} path="/404" />
      <section className="section-pad">
        <div className="container-site max-w-lg text-center">
          <p className="text-sm font-semibold text-signal-teal">404</p>
          <h1 className="mt-2 heading-display">{p.title}</h1>
          <p className="prose-muted mt-4">{p.body}</p>
          <div className="mt-8 flex justify-center gap-3">
            <Button to="/">{t.common.backHome}</Button>
            <Button variant="secondary" to="/contact">
              {t.nav.contact}
            </Button>
          </div>
        </div>
      </section>
    </>
  )
}
