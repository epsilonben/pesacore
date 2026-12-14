export const APP_URL = import.meta.env.VITE_APP_URL || 'http://localhost:3000'
export const SITE_URL = import.meta.env.VITE_SITE_URL || 'http://localhost:5174'
export const API_BASE = import.meta.env.VITE_API_URL || '/api'
export const PHONE_DISPLAY = '+225 01 53 28 27 51'
export const PHONE_HREF = 'tel:+2250153282751'
export const CONTACT_EMAIL = 'contact@pesacore.ci'
export const SUPPORT_EMAIL = 'support@pesacore.ci'

export const NAV_LINK_KEYS = [
  { to: '/', key: 'home' as const },
  { to: '/plateforme', key: 'platform' as const },
  { to: '/fonctionnalites', key: 'features' as const },
  { to: '/secteurs', key: 'sectors' as const },
  { to: '/ressources', key: 'resources' as const },
  { to: '/a-propos', key: 'about' as const },
  { to: '/contact', key: 'contact' as const },
]
