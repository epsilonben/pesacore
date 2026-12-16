import { FormEvent, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { CheckCircle2 } from 'lucide-react'
import { Seo } from '@/components/ui/Seo'
import { Button } from '@/components/ui/Button'
import { submitAccessRequest } from '@/lib/api'
import { WeighingHeroVisual } from '@/components/illustrations/WeighingHeroVisual'
import { useI18n } from '@/i18n/LanguageContext'

const ACTIVITY_VALUES = ['WEIGHING', 'LOTS', 'STOCKS', 'TRANSFERS', 'SALES', 'EXPORT', 'OTHER'] as const
const REQUEST_VALUES = ['PRESENTATION', 'ACCESS', 'DIGITALIZATION', 'COMMERCIAL'] as const

export function AccessRequestPage() {
  const { t } = useI18n()
  const a = t.pages.access
  const navigate = useNavigate()
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [activities, setActivities] = useState<string[]>([])
  const STEPS = [a.step1, a.step2, a.step3]
  const BENEFITS = [a.b1, a.b2, a.b3, a.b4]

  function toggleActivity(value: string) {
    setActivities((prev) =>
      prev.includes(value) ? prev.filter((v) => v !== value) : [...prev, value],
    )
  }

  async function onSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    setError(null)
    const form = e.currentTarget
    const data = new FormData(form)

    if (String(data.get('website_url') || '').trim()) {
      navigate('/demander-un-acces/confirmation', { state: { reference: 'PCA-OK' } })
      return
    }

    if (!data.get('privacy_accepted')) {
      setError(a.privacyRequired)
      return
    }
    if (activities.length === 0) {
      setError(a.activityRequired)
      return
    }

    const payload = {
      first_name: String(data.get('first_name') || '').trim(),
      last_name: String(data.get('last_name') || '').trim(),
      job_title: String(data.get('job_title') || '').trim(),
      email: String(data.get('email') || '').trim(),
      phone: String(data.get('phone') || '').trim(),
      country: String(data.get('country') || '').trim(),
      company_name: String(data.get('company_name') || '').trim(),
      industry: String(data.get('industry') || '').trim(),
      website: String(data.get('website') || '').trim() || undefined,
      company_location: String(data.get('company_location') || '').trim(),
      company_size: String(data.get('company_size') || '').trim() || undefined,
      request_type: String(data.get('request_type') || '').trim(),
      activities,
      sites_count: String(data.get('sites_count') || '').trim() || undefined,
      need_description: String(data.get('need_description') || '').trim(),
      privacy_accepted: true,
      website_url: '',
    }

    setLoading(true)
    try {
      const res = await submitAccessRequest(payload)
      navigate('/demander-un-acces/confirmation', { state: { reference: res.reference } })
    } catch (err) {
      setError(err instanceof Error ? err.message : a.submitting)
    } finally {
      setLoading(false)
    }
  }

  const field =
    'mt-1.5 w-full rounded-lg border border-core-navy/15 bg-white px-3 py-2.5 text-sm text-core-navy outline-none transition focus:border-signal-teal focus:ring-2 focus:ring-signal-teal/20'
  const label = 'block text-sm font-medium text-core-navy'

  return (
    <>
      <Seo title={a.title} description={a.seoDesc} path="/demander-un-acces" />
      <section className="w-full bg-light-mist/80 section-pad">
        <div className="container-site grid gap-10 lg:grid-cols-2 lg:items-start xl:gap-14">
          <div className="space-y-8 lg:sticky lg:top-24">
            <div>
              <p className="eyebrow">{a.eyebrow}</p>
              <h1 className="heading-display mt-3">{a.h1}</h1>
              <p className="prose-muted mt-4">{a.intro}</p>
            </div>
            <img
              src="/images/hero-weighbridge.jpg"
              alt=""
              className="hidden w-full rounded-md object-cover shadow-soft aspect-[16/10] sm:block lg:hidden"
            />
            <div>
              <p className="text-sm font-semibold text-core-navy">{a.afterSend}</p>
              <ol className="mt-4 space-y-3">
                {STEPS.map((s, i) => (
                  <li key={s} className="flex gap-3 text-sm text-core-navy/70">
                    <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-signal-teal text-xs font-bold text-white">
                      {i + 1}
                    </span>
                    {s}
                  </li>
                ))}
              </ol>
            </div>
            <ul className="space-y-2">
              {BENEFITS.map((b) => (
                <li key={b} className="flex items-start gap-2 text-sm text-core-navy/75">
                  <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-signal-teal" />
                  {b}
                </li>
              ))}
            </ul>
            <div className="hidden pb-8 lg:block">
              <WeighingHeroVisual />
            </div>
          </div>

          <form onSubmit={onSubmit} className="relative rounded-md border border-core-navy/10 bg-white p-6 shadow-soft sm:p-8">
            <h2 className="text-lg font-semibold text-core-navy">{a.requester}</h2>
            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              <div>
                <label className={label} htmlFor="first_name">{a.firstName}</label>
                <input id="first_name" name="first_name" required className={field} autoComplete="given-name" />
              </div>
              <div>
                <label className={label} htmlFor="last_name">{a.lastName}</label>
                <input id="last_name" name="last_name" required className={field} autoComplete="family-name" />
              </div>
              <div>
                <label className={label} htmlFor="job_title">{a.jobTitle}</label>
                <input id="job_title" name="job_title" required className={field} />
              </div>
              <div>
                <label className={label} htmlFor="email">{a.email}</label>
                <input id="email" name="email" type="email" required className={field} autoComplete="email" />
              </div>
              <div>
                <label className={label} htmlFor="phone">{a.phone}</label>
                <input id="phone" name="phone" required className={field} autoComplete="tel" />
              </div>
              <div>
                <label className={label} htmlFor="country">{a.country}</label>
                <input id="country" name="country" required className={field} autoComplete="country-name" />
              </div>
            </div>

            <h2 className="mt-8 text-lg font-semibold text-core-navy">{a.company}</h2>
            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              <div className="sm:col-span-2">
                <label className={label} htmlFor="company_name">{a.companyName}</label>
                <input id="company_name" name="company_name" required className={field} />
              </div>
              <div>
                <label className={label} htmlFor="industry">{a.industry}</label>
                <input id="industry" name="industry" required className={field} />
              </div>
              <div>
                <label className={label} htmlFor="website">{a.website}</label>
                <input id="website" name="website" type="url" className={field} placeholder="https://" />
              </div>
              <div>
                <label className={label} htmlFor="company_location">{a.location}</label>
                <input id="company_location" name="company_location" required className={field} />
              </div>
              <div>
                <label className={label} htmlFor="company_size">{a.companySize}</label>
                <select id="company_size" name="company_size" className={field} defaultValue="">
                  <option value="">{a.sizeUnspecified}</option>
                  <option value="1-10">1-10</option>
                  <option value="11-50">11-50</option>
                  <option value="51-200">51-200</option>
                  <option value="200+">200+</option>
                </select>
              </div>
            </div>

            <h2 className="mt-8 text-lg font-semibold text-core-navy">{a.need}</h2>
            <div className="mt-4 space-y-4">
              <div>
                <label className={label} htmlFor="request_type">{a.requestType}</label>
                <select id="request_type" name="request_type" required className={field} defaultValue="PRESENTATION">
                  {REQUEST_VALUES.map((value) => (
                    <option key={value} value={value}>
                      {t.form.requestTypes[value]}
                    </option>
                  ))}
                </select>
              </div>
              <fieldset>
                <legend className={label}>{a.activities}</legend>
                <div className="mt-3 grid gap-2 sm:grid-cols-2">
                  {ACTIVITY_VALUES.map((value) => (
                    <label key={value} className="flex items-center gap-2 text-sm text-core-navy/80">
                      <input
                        type="checkbox"
                        checked={activities.includes(value)}
                        onChange={() => toggleActivity(value)}
                        className="rounded border-core-navy/30 text-signal-teal focus:ring-signal-teal"
                      />
                      {t.form.activities[value]}
                    </label>
                  ))}
                </div>
              </fieldset>
              <div>
                <label className={label} htmlFor="sites_count">{a.sitesCount}</label>
                <input id="sites_count" name="sites_count" className={field} />
              </div>
              <div>
                <label className={label} htmlFor="need_description">{a.needDesc}</label>
                <textarea
                  id="need_description"
                  name="need_description"
                  required
                  rows={5}
                  className={field}
                  placeholder={a.needPlaceholder}
                />
              </div>
            </div>

            {/* Honeypot */}
            <div className="absolute -left-[9999px] opacity-0" aria-hidden="true">
              <label htmlFor="website_url">Ne pas remplir</label>
              <input id="website_url" name="website_url" tabIndex={-1} autoComplete="off" />
            </div>

            <label className="mt-6 flex items-start gap-3 text-sm text-core-navy/75">
              <input
                type="checkbox"
                name="privacy_accepted"
                value="1"
                required
                className="mt-1 rounded border-core-navy/30 text-signal-teal focus:ring-signal-teal"
              />
              <span>
                {a.privacy.replace(a.privacyLink, '')}{' '}
                <a href="/confidentialite" className="font-semibold text-signal-teal hover:underline">
                  {a.privacyLink}
                </a>
              </span>
            </label>

            {error && (
              <p className="mt-4 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700" role="alert">
                {error}
              </p>
            )}

            <Button type="submit" className="mt-6 w-full sm:w-auto" disabled={loading}>
              {loading ? a.submitting : a.submit}
            </Button>
            <p className="mt-3 text-xs text-core-navy/45">{a.noAutoAccount}</p>
          </form>
        </div>
      </section>
    </>
  )
}
