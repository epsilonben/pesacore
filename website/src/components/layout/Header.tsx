import { useEffect, useState } from 'react'
import { Link, NavLink } from 'react-router-dom'
import { Menu, X } from 'lucide-react'
import { NAV_LINK_KEYS } from '@/lib/config'
import { Button } from '@/components/ui/Button'
import { TopBar } from './TopBar'
import { useI18n } from '@/i18n/LanguageContext'
import { cn } from '@/lib/cn'

export function Header() {
  const { t } = useI18n()
  const [open, setOpen] = useState(false)
  const [scrolled, setScrolled] = useState(false)

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 8)
    onScroll()
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  useEffect(() => {
    document.body.style.overflow = open ? 'hidden' : ''
    return () => {
      document.body.style.overflow = ''
    }
  }, [open])

  const navLinks = NAV_LINK_KEYS.map((link) => ({
    to: link.to,
    label: t.nav[link.key],
  }))

  return (
    <header
      className={cn(
        'sticky top-0 z-50 w-full border-b transition-colors',
        scrolled || open
          ? 'border-core-navy/10 bg-white/95 backdrop-blur'
          : 'border-transparent bg-white/90 backdrop-blur',
      )}
    >
      <TopBar />

      <div className="container-site flex h-14 items-center justify-between gap-4 lg:h-16">
        <Link to="/" className="flex shrink-0 items-center gap-2" onClick={() => setOpen(false)}>
          <img
            src="/images/logo-pesacore-light-sf.png"
            alt="PESACORE"
            className="h-9 w-auto object-contain sm:h-10"
            onError={(e) => {
              const img = e.currentTarget
              if (img.dataset.fallbackApplied === '1') return
              img.dataset.fallbackApplied = '1'
              img.src = '/images/logo-pesacore-light.png'
            }}
          />
        </Link>

        <nav className="hidden items-center gap-1 xl:flex" aria-label={t.nav.mainNav}>
          {navLinks.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              end={link.to === '/'}
              className={({ isActive }) =>
                cn(
                  'rounded-md px-3 py-2 text-sm font-medium transition',
                  isActive
                    ? 'bg-light-mist text-core-navy'
                    : 'text-core-navy/65 hover:bg-light-mist hover:text-core-navy',
                )
              }
            >
              {link.label}
            </NavLink>
          ))}
        </nav>

        <div className="hidden items-center gap-2 lg:flex">
          <Button to="/demander-un-acces">{t.nav.requestAccess}</Button>
        </div>

        <button
          type="button"
          className="inline-flex rounded-md p-2 text-core-navy xl:hidden"
          aria-expanded={open}
          aria-controls="mobile-nav"
          aria-label={open ? t.nav.closeMenu : t.nav.openMenu}
          onClick={() => setOpen((v) => !v)}
        >
          {open ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
        </button>
      </div>

      {open && (
        <div id="mobile-nav" className="border-t border-core-navy/10 bg-white xl:hidden">
          <nav className="container-site flex flex-col gap-1 py-4" aria-label={t.nav.mobileNav}>
            {navLinks.map((link) => (
              <NavLink
                key={link.to}
                to={link.to}
                end={link.to === '/'}
                onClick={() => setOpen(false)}
                className={({ isActive }) =>
                  cn(
                    'rounded-md px-3 py-3 text-base font-medium',
                    isActive ? 'bg-light-mist text-core-navy' : 'text-core-navy/75',
                  )
                }
              >
                {link.label}
              </NavLink>
            ))}
            <Link
              to="/contact"
              onClick={() => setOpen(false)}
              className="rounded-md px-3 py-3 text-base font-medium text-core-navy/75 sm:hidden"
            >
              {t.topbar.contactUs}
            </Link>
            <div className="mt-3 flex flex-col gap-2 border-t border-core-navy/10 pt-4">
              <Button to="/demander-un-acces" onClick={() => setOpen(false)}>
                {t.nav.requestAccess}
              </Button>
            </div>
          </nav>
        </div>
      )}
    </header>
  )
}
