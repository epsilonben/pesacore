import { useId, useState } from 'react'
import { Link } from 'react-router-dom'
import { Minus, Plus } from 'lucide-react'
import { APP_URL, CONTACT_EMAIL, PHONE_DISPLAY, PHONE_HREF, SUPPORT_EMAIL } from '@/lib/config'
import { useI18n } from '@/i18n/LanguageContext'
import { cn } from '@/lib/cn'

type FooterLink = { to?: string; href?: string; label: string; external?: boolean }

type FooterColumn = {
  id: string
  title: string
  links?: FooterLink[]
  contact?: boolean
}

function ColumnLinks({ links }: { links: FooterLink[] }) {
  return (
    <ul className="space-y-2.5">
      {links.map((link) => (
        <li key={link.to || link.href || link.label}>
          {link.href ? (
            <a
              href={link.href}
              className="text-sm text-core-navy/75 transition hover:text-signal-teal"
              {...(link.external ? { target: '_blank', rel: 'noopener noreferrer' } : {})}
            >
              {link.label}
            </a>
          ) : (
            <Link to={link.to!} className="text-sm text-core-navy/75 transition hover:text-signal-teal">
              {link.label}
            </Link>
          )}
        </li>
      ))}
    </ul>
  )
}

function ContactBlock() {
  const { t } = useI18n()
  return (
    <ul className="space-y-2.5 text-sm text-core-navy/75">
      <li>
        <a href={PHONE_HREF} className="transition hover:text-signal-teal">
          {PHONE_DISPLAY}
        </a>
      </li>
      <li>
        <a href={`mailto:${CONTACT_EMAIL}`} className="transition hover:text-signal-teal">
          {CONTACT_EMAIL}
        </a>
      </li>
      <li>
        <a href={`mailto:${SUPPORT_EMAIL}`} className="transition hover:text-signal-teal">
          {SUPPORT_EMAIL}
        </a>
      </li>
      <li className="pt-1">
        <a href={APP_URL} className="font-medium text-signal-teal transition hover:underline">
          {t.footer.login}
        </a>
      </li>
    </ul>
  )
}

function DesktopColumns({ columns }: { columns: FooterColumn[] }) {
  return (
    <div className="hidden gap-10 md:grid md:grid-cols-3 lg:grid-cols-5">
      {columns.map((col) => (
        <div key={col.id}>
          <h2 className="text-[0.95rem] font-semibold text-core-navy">{col.title}</h2>
          <div className="mt-4">
            {col.contact ? <ContactBlock /> : col.links ? <ColumnLinks links={col.links} /> : null}
          </div>
        </div>
      ))}
    </div>
  )
}

function MobileAccordion({ columns }: { columns: FooterColumn[] }) {
  const { t } = useI18n()
  const baseId = useId()
  const [openId, setOpenId] = useState<string | null>(null)

  return (
    <div className="md:hidden">
      {columns.map((col) => {
        const open = openId === col.id
        const panelId = `${baseId}-${col.id}`
        return (
          <div key={col.id} className="border-b border-core-navy/10">
            <button
              type="button"
              className="flex w-full items-center justify-between py-4 text-left"
              aria-expanded={open}
              aria-controls={panelId}
              onClick={() => setOpenId(open ? null : col.id)}
            >
              <span className="text-sm font-semibold uppercase tracking-wide text-core-navy">
                {col.title}
              </span>
              <span className="text-core-navy/50" aria-hidden>
                {open ? <Minus className="h-4 w-4" /> : <Plus className="h-4 w-4" />}
              </span>
              <span className="sr-only">{open ? t.footer.collapse : t.footer.expand}</span>
            </button>
            <div
              id={panelId}
              className={cn('overflow-hidden pb-4', open ? 'block' : 'hidden')}
            >
              {col.contact ? <ContactBlock /> : col.links ? <ColumnLinks links={col.links} /> : null}
            </div>
          </div>
        )
      })}
    </div>
  )
}

export function Footer() {
  const { t } = useI18n()
  const year = new Date().getFullYear()

  const columns: FooterColumn[] = [
    {
      id: 'product',
      title: t.footer.product,
      links: [
        { to: '/plateforme', label: t.nav.platform },
        { to: '/fonctionnalites', label: t.nav.features },
        { to: '/comment-ca-marche', label: t.footer.howItWorks },
        { to: '/secteurs', label: t.nav.sectors },
      ],
    },
    {
      id: 'resources',
      title: t.footer.resources,
      links: [
        { to: '/ressources', label: t.nav.resources },
        { to: '/#faq', label: t.footer.faq },
        { to: '/demander-un-acces', label: t.footer.requestAccess },
      ],
    },
    {
      id: 'company',
      title: t.footer.company,
      links: [
        { to: '/a-propos', label: t.nav.about },
        { to: '/contact', label: t.nav.contact },
        { to: '/demander-un-acces', label: t.nav.requestAccess },
      ],
    },
    {
      id: 'legal',
      title: t.footer.legalCol,
      links: [
        { to: '/mentions-legales', label: t.footer.legal },
        { to: '/confidentialite', label: t.footer.privacy },
        { to: '/conditions', label: t.footer.terms },
      ],
    },
    {
      id: 'contact',
      title: t.footer.contact,
      contact: true,
    },
  ]

  const bottomLegal = [
    { to: '/mentions-legales', label: t.footer.legal },
    { to: '/confidentialite', label: t.footer.privacy },
    { to: '/conditions', label: t.footer.terms },
  ]

  return (
    <footer className="w-full border-t border-core-navy/10 bg-[#F4F7F6] text-core-navy">
      <div className="container-site py-12 md:py-16">
        <div className="mb-10 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <Link to="/" className="inline-block">
              <img
                src="/images/logo-pesacore-light-sf.png"
                alt="PESACORE"
                className="h-9 w-auto object-contain"
                onError={(e) => {
                  const img = e.currentTarget
                  if (img.dataset.fallbackApplied === '1') return
                  img.dataset.fallbackApplied = '1'
                  img.src = '/images/logo-pesacore-light.png'
                }}
              />
            </Link>
            <p className="mt-3 max-w-md text-sm leading-relaxed text-core-navy/60">{t.footer.blurb}</p>
          </div>
        </div>

        <DesktopColumns columns={columns} />
        <MobileAccordion columns={columns} />
      </div>

      <div className="border-t border-core-navy/10 bg-white">
        <div className="container-site flex flex-col gap-3 py-5 text-xs text-core-navy/50 sm:flex-row sm:items-center sm:justify-between">
          <p>
            © {year} PESACORE. {t.footer.rights}
          </p>
          <nav aria-label={t.footer.legalCol} className="flex flex-wrap gap-x-4 gap-y-1">
            {bottomLegal.map((l) => (
              <Link key={l.to} to={l.to} className="transition hover:text-signal-teal">
                {l.label}
              </Link>
            ))}
          </nav>
        </div>
      </div>
    </footer>
  )
}
