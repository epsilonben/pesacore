import { FormEvent, useState } from 'react'
import { Mail, Phone, LifeBuoy } from 'lucide-react'
import { Seo } from '@/components/ui/Seo'
import { Button } from '@/components/ui/Button'
import { submitContact } from '@/lib/api'
import { CONTACT_EMAIL, PHONE_DISPLAY, PHONE_HREF, SUPPORT_EMAIL } from '@/lib/config'
import { useI18n } from '@/i18n/LanguageContext'

export function ContactPage() {
  const { t } = useI18n()
  const c = t.pages.contact
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [done, setDone] = useState<{ reference: string } | null>(null)

  async function onSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    setError(null)
    const form = e.currentTarget
    const data = new FormData(form)

    if (String(data.get('website_url') || '').trim()) {
      setDone({ reference: 'PCA-OK' })
      return
    }
    if (!data.get('privacy_accepted')) {
      setError(c.privacyRequired)
      return
    }

    setLoading(true)
    try {
      const res = await submitContact({
        first_name: String(data.get('first_name') || '').trim(),
        last_name: String(data.get('last_name') || '').trim(),
        email: String(data.get('email') || '').trim(),
        phone: String(data.get('phone') || '').trim() || undefined,
        subject: String(data.get('subject') || '').trim(),
        message: String(data.get('message') || '').trim(),
        privacy_accepted: true,
        website_url: '',
      })
      setDone({ reference: res.reference })
      form.reset()
    } catch (err) {
      setError(err instanceof Error ? err.message : c.sending)
    } finally {
      setLoading(false)
    }
  }

  const field =
    'mt-1.5 w-full rounded-md border border-core-navy/15 px-3 py-2.5 text-sm outline-none focus:border-signal-teal focus:ring-2 focus:ring-signal-teal/20'
  const label = 'block text-sm font-medium text-core-navy'

  return (
    <>
      <Seo title={c.title} description={c.seoDesc} path="/contact" />
      <section className="w-full bg-light-mist section-pad">
        <div className="container-site grid gap-10 lg:grid-cols-2 xl:gap-14">
          <div>
            <p className="eyebrow">{c.eyebrow}</p>
            <h1 className="heading-display mt-3">{c.h1}</h1>
            <p className="prose-muted mt-4">{c.intro}</p>
            <img
              src="/images/pesee-console.jpg"
              alt=""
              className="mt-6 aspect-[16/10] w-full rounded-md object-cover shadow-soft"
            />
            <div className="mt-6 rounded-md border border-core-navy/8 bg-white p-5 text-sm text-core-navy/70">
              <p className="font-semibold text-core-navy">{c.coords}</p>
              <ul className="mt-4 space-y-3">
                <li className="flex items-start gap-3">
                  <Mail className="mt-0.5 h-4 w-4 shrink-0 text-signal-teal" aria-hidden />
                  <div>
                    <p className="text-xs font-medium uppercase tracking-wide text-core-navy/45">
                      {c.emailLabel}
                    </p>
                    <a
                      href={`mailto:${CONTACT_EMAIL}`}
                      className="font-medium text-core-navy transition hover:text-signal-teal"
                    >
                      {CONTACT_EMAIL}
                    </a>
                  </div>
                </li>
                <li className="flex items-start gap-3">
                  <Phone className="mt-0.5 h-4 w-4 shrink-0 text-signal-teal" aria-hidden />
                  <div>
                    <p className="text-xs font-medium uppercase tracking-wide text-core-navy/45">
                      {c.phoneLabel}
                    </p>
                    <a
                      href={PHONE_HREF}
                      className="font-medium text-core-navy transition hover:text-signal-teal"
                    >
                      {PHONE_DISPLAY}
                    </a>
                  </div>
                </li>
                <li className="flex items-start gap-3">
                  <LifeBuoy className="mt-0.5 h-4 w-4 shrink-0 text-signal-teal" aria-hidden />
                  <div>
                    <p className="text-xs font-medium uppercase tracking-wide text-core-navy/45">
                      {c.supportLabel}
                    </p>
                    <a
                      href={`mailto:${SUPPORT_EMAIL}`}
                      className="font-medium text-core-navy transition hover:text-signal-teal"
                    >
                      {SUPPORT_EMAIL}
                    </a>
                  </div>
                </li>
              </ul>
              <Button className="mt-5" variant="secondary" to="/demander-un-acces">
                {t.common.requestAccess}
              </Button>
            </div>
          </div>

          {done ? (
            <div className="rounded-md border border-signal-teal/30 bg-white p-8 shadow-soft">
              <h2 className="text-lg font-semibold text-core-navy">{c.sent}</h2>
              <p className="mt-3 text-sm text-core-navy/70">
                {c.reference} : <strong>{done.reference}</strong>
              </p>
              <p className="mt-2 text-sm text-core-navy/65">{c.replySoon}</p>
              <Button className="mt-6" variant="secondary" onClick={() => setDone(null)}>
                {c.another}
              </Button>
            </div>
          ) : (
            <form
              onSubmit={onSubmit}
              className="relative rounded-md border border-core-navy/10 bg-white p-6 shadow-soft sm:p-8"
            >
              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <label className={label} htmlFor="c_first_name">
                    {c.firstName}
                  </label>
                  <input id="c_first_name" name="first_name" required className={field} />
                </div>
                <div>
                  <label className={label} htmlFor="c_last_name">
                    {c.lastName}
                  </label>
                  <input id="c_last_name" name="last_name" required className={field} />
                </div>
                <div>
                  <label className={label} htmlFor="c_email">
                    {c.email}
                  </label>
                  <input id="c_email" name="email" type="email" required className={field} />
                </div>
                <div>
                  <label className={label} htmlFor="c_phone">
                    {c.phone}
                  </label>
                  <input id="c_phone" name="phone" className={field} />
                </div>
                <div className="sm:col-span-2">
                  <label className={label} htmlFor="c_subject">
                    {c.subject}
                  </label>
                  <input id="c_subject" name="subject" required className={field} />
                </div>
                <div className="sm:col-span-2">
                  <label className={label} htmlFor="c_message">
                    {c.message}
                  </label>
                  <textarea id="c_message" name="message" required rows={5} className={field} />
                </div>
              </div>
              <div className="absolute -left-[9999px] opacity-0" aria-hidden>
                <input name="website_url" tabIndex={-1} autoComplete="off" />
              </div>
              <label className="mt-5 flex items-start gap-3 text-sm text-core-navy/75">
                <input type="checkbox" name="privacy_accepted" value="1" required className="mt-1" />
                <span>{c.privacyLabel}</span>
              </label>
              {error && <p className="mt-4 text-sm text-red-600">{error}</p>}
              <Button type="submit" className="mt-6" disabled={loading}>
                {loading ? c.sending : c.send}
              </Button>
            </form>
          )}
        </div>
      </section>
    </>
  )
}
