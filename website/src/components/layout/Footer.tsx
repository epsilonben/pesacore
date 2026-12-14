import { Link } from 'react-router-dom'
import { NAV_LINK_KEYS } from '@/lib/config'
import { useI18n } from '@/i18n/LanguageContext'

export function Footer() {
  const { t } = useI18n()

  const legal = [
    { to: '/mentions-legales', label: t.footer.legal },
    { to: '/confidentialite', label: t.footer.privacy },
    { to: '/conditions', label: t.footer.terms },
  ]

  return (
    <footer className="w-full border-t border-core-navy/10 bg-core-navy text-white">
      <div className="container-site grid gap-10 py-14 sm:grid-cols-2 lg:grid-cols-4">
        <div className="lg:col-span-2">
          <img
            src="/images/logo-pesacore-dark-nobg.png"
            alt="PESACORE"
            className="h-10 w-auto object-contain"
            onError={(e) => {
              const img = e.currentTarget
              if (img.dataset.fallbackApplied === '1') return
              img.dataset.fallbackApplied = '1'
              img.src = '/images/logo-pesacore-dark-sf.png'
            }}
          />
          <p className="mt-4 max-w-md text-sm leading-relaxed text-white/70">{t.footer.blurb}</p>
        </div>
        <div>
          <p className="text-sm font-semibold">{t.footer.navigation}</p>
          <ul className="mt-4 space-y-2">
            {NAV_LINK_KEYS.map((l) => (
              <li key={l.to}>
                <Link to={l.to} className="text-sm text-white/65 transition hover:text-white">
                  {t.nav[l.key]}
                </Link>
              </li>
            ))}
            <li>
              <Link to="/demander-un-acces" className="text-sm text-white/65 transition hover:text-white">
                {t.nav.requestAccess}
              </Link>
            </li>
          </ul>
        </div>
        <div>
          <p className="text-sm font-semibold">{t.footer.information}</p>
          <ul className="mt-4 space-y-2">
            {legal.map((l) => (
              <li key={l.to}>
                <Link to={l.to} className="text-sm text-white/65 transition hover:text-white">
                  {l.label}
                </Link>
              </li>
            ))}
            <li>
              <Link to="/comment-ca-marche" className="text-sm text-white/65 transition hover:text-white">
                {t.nav.howItWorks}
              </Link>
            </li>
          </ul>
        </div>
      </div>
      <div className="border-t border-white/10">
        <div className="container-site flex flex-col gap-2 py-5 text-xs text-white/45 sm:flex-row sm:items-center sm:justify-between">
          <p>
            © {new Date().getFullYear()} PESACORE. {t.footer.rights}
          </p>
          <p>{t.footer.publicNote}</p>
        </div>
      </div>
    </footer>
  )
}
