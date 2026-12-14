export type Locale = 'fr' | 'en'

const STORAGE_KEY = 'pesacore_lang'

export function getStoredLocale(): Locale | null {
  try {
    const v = localStorage.getItem(STORAGE_KEY)
    if (v === 'fr' || v === 'en') return v
  } catch {
    /* ignore */
  }
  return null
}

export function storeLocale(locale: Locale) {
  try {
    localStorage.setItem(STORAGE_KEY, locale)
  } catch {
    /* ignore */
  }
}

/** Détecte FR/EN via navigateur, puis fuseau horaire. Défaut: fr. */
export function detectLocale(): Locale {
  const stored = getStoredLocale()
  if (stored) return stored

  const candidates = [
    ...(typeof navigator !== 'undefined' ? navigator.languages || [] : []),
    typeof navigator !== 'undefined' ? navigator.language : '',
  ].filter(Boolean)

  for (const raw of candidates) {
    const code = raw.toLowerCase()
    if (code.startsWith('fr')) return 'fr'
    if (code.startsWith('en')) return 'en'
  }

  try {
    const tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''
    if (
      /Abidjan|Dakar|Bamako|Ouagadougou|Lome|Porto-Novo|Brazzaville|Kinshasa|Algiers|Casablanca|Tunis|Paris|Brussels|Luxembourg|Montreal|Africa\//i.test(
        tz,
      )
    ) {
      return 'fr'
    }
    if (/London|New_York|Chicago|Los_Angeles|Toronto|Sydney|America\/|Europe\/London|Pacific\//i.test(tz)) {
      return 'en'
    }
  } catch {
    /* ignore */
  }

  return 'fr'
}
