import { API_BASE } from './config'

export type AccessRequestPayload = {
  first_name: string
  last_name: string
  job_title: string
  email: string
  phone: string
  country: string
  company_name: string
  industry: string
  website?: string
  company_location: string
  company_size?: string
  request_type: string
  activities: string[]
  sites_count?: string
  need_description: string
  privacy_accepted: boolean
  website_url?: string // honeypot
}

export type AccessRequestResponse = {
  reference: string
  status: string
  message: string
}

export type ContactPayload = {
  first_name: string
  last_name: string
  email: string
  phone?: string
  subject: string
  message: string
  privacy_accepted: boolean
  website_url?: string
}

async function postJson<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
    body: JSON.stringify(body),
  })

  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    const detail =
      (data as { detail?: string }).detail ||
      (data as { message?: string }).message ||
      Object.values(data as Record<string, unknown>)
        .flat()
        .join(' ') ||
      'Une erreur est survenue.'
    throw new Error(typeof detail === 'string' ? detail : 'Une erreur est survenue.')
  }
  return data as T
}

export function submitAccessRequest(payload: AccessRequestPayload) {
  return postJson<AccessRequestResponse>('/public/access-requests/', payload)
}

export function submitContact(payload: ContactPayload) {
  return postJson<AccessRequestResponse>('/public/contact/', payload)
}
