import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { LogIn, Phone } from 'lucide-react'
import { APP_URL, PHONE_DISPLAY, PHONE_HREF } from '@/lib/config'
import { useI18n } from '@/i18n/LanguageContext'
import type { Locale } from '@/i18n/detect'
import { cn } from '@/lib/cn'

function FlagFr({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 16" className={className} aria-hidden>
      <rect width="8" height="16" fill="#002395" />
      <rect x="8" width="8" height="16" fill="#fff" />
      <rect x="16" width="8" height="16" fill="#ED2939" />
    </svg>
  )
}

function FlagEn({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 16" className={className} aria-hidden>
      <rect width="24" height="16" fill="#012169" />
      <path d="M0 0 L24 16 M24 0 L0 16" stroke="#fff" strokeWidth="3" />
      <path d="M0 0 L24 16 M24 0 L0 16" stroke="#C8102E" strokeWidth="1.5" />
      <path d="M12 0 V16 M0 8 H24" stroke="#fff" strokeWidth="5" />
      <path d="M12 0 V16 M0 8 H24" stroke="#C8102E" strokeWidth="2.5" />
    </svg>
  )
}

export function TopBar() {
  const { t, locale, setLocale } = useI18n()
  const [langOpen, setLangOpen] = useState(false)
  const menuRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const onDoc = (e: MouseEvent) => {
      if (!menuRef.current?.contains(e.target as Node)) setLangOpen(false)
    }
    document.addEventListener('mousedown', onDoc)
    return () => document.removeEventListener('mousedown', onDoc)
  }, [])

  const selectLang = (next: Locale) => {
    setLocale(next)
    setLangOpen(false)
  }

  return (
    <div className="w-full border-b border-core-navy/5 bg-[#E8EEEC] text-core-navy">
      <div className="container-site flex h-9 items-center justify-between gap-3 text-xs sm:h-10 sm:text-[13px]">
        <div className="flex min-w-0 items-center gap-3 sm:gap-5">
          <a
            href={PHONE_HREF}
            className="inline-flex items-center gap-1.5 font-medium text-core-navy/80 transition hover:text-core-navy"
          >
            <Phone className="h-3.5 w-3.5 shrink-0 text-signal-teal" aria-hidden />
            <span className="truncate">{PHONE_DISPLAY}</span>
          </a>
          <Link
            to="/contact"
            className="hidden font-medium text-core-navy/70 transition hover:text-core-navy sm:inline"
          >
            {t.topbar.contactUs}
          </Link>
        </div>

        <div className="flex items-center gap-1 sm:gap-2">
          <div className="relative" ref={menuRef}>
            <button
              type="button"
              className={cn(
                'inline-flex items-center gap-1.5 rounded-md px-2 py-1 font-medium text-core-navy/75 transition hover:bg-white/70 hover:text-core-navy',
                langOpen && 'bg-white/70 text-core-navy',
              )}
              aria-haspopup="listbox"
              aria-expanded={langOpen}
              aria-label={t.topbar.language}
              onClick={() => setLangOpen((v) => !v)}
            >
              {locale === 'fr' ? (
                <FlagFr className="h-3.5 w-5 rounded-[2px] border border-core-navy/10" />
              ) : (
                <FlagEn className="h-3.5 w-5 rounded-[2px] border border-core-navy/10" />
              )}
              <span className="hidden uppercase sm:inline">{locale}</span>
            </button>
            {langOpen && (
              <ul
                role="listbox"
                className="absolute right-0 z-50 mt-1 min-w-[140px] overflow-hidden rounded-md border border-core-navy/10 bg-white py-1 shadow-soft"
              >
                <li>
                  <button
                    type="button"
                    role="option"
                    aria-selected={locale === 'fr'}
                    className={cn(
                      'flex w-full items-center gap-2 px-3 py-2 text-left text-xs font-medium transition hover:bg-light-mist',
                      locale === 'fr' && 'bg-light-mist text-core-navy',
                    )}
                    onClick={() => selectLang('fr')}
                  >
                    <FlagFr className="h-3.5 w-5 rounded-[2px] border border-core-navy/10" />
                    {t.topbar.french}
                  </button>
                </li>
                <li>
                  <button
                    type="button"
                    role="option"
                    aria-selected={locale === 'en'}
                    className={cn(
                      'flex w-full items-center gap-2 px-3 py-2 text-left text-xs font-medium transition hover:bg-light-mist',
                      locale === 'en' && 'bg-light-mist text-core-navy',
                    )}
                    onClick={() => selectLang('en')}
                  >
                    <FlagEn className="h-3.5 w-5 rounded-[2px] border border-core-navy/10" />
                    {t.topbar.english}
                  </button>
                </li>
              </ul>
            )}
          </div>

          <a
            href={APP_URL}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center justify-center rounded-md p-1.5 text-core-navy/75 transition hover:bg-white/70 hover:text-core-navy"
            aria-label={t.topbar.login}
            title={t.topbar.login}
          >
            <LogIn className="h-4 w-4" />
          </a>
        </div>
      </div>
    </div>
  )
}
