import { Seo } from '@/components/ui/Seo'
import { SITE_URL } from '@/lib/config'
import { useI18n } from '@/i18n/LanguageContext'
import {
  BenefitsSection,
  CtaSection,
  DomainsSection,
  FaqSection,
  FeaturesZoomSection,
  HeroSection,
  OrganizationSection,
  ProblemsSection,
  ProcessSection,
  SectorsSection,
} from '@/components/sections/HomeSections'

export function HomePage() {
  const { t } = useI18n()
  return (
    <>
      <Seo
        title={t.home.seoTitle}
        description={t.home.seoDesc}
        path="/"
        jsonLd={[
          {
            '@context': 'https://schema.org',
            '@type': 'Organization',
            name: 'PESACORE',
            url: SITE_URL,
            logo: `${SITE_URL}/images/logo-pesacore-light-sf.png`,
          },
          {
            '@context': 'https://schema.org',
            '@type': 'SoftwareApplication',
            name: 'PESACORE',
            applicationCategory: 'BusinessApplication',
            operatingSystem: 'Web',
            description: t.home.seoDesc,
            url: SITE_URL,
          },
        ]}
      />
      <HeroSection />
      <ProblemsSection />
      <DomainsSection />
      <ProcessSection />
      <FeaturesZoomSection />
      <OrganizationSection />
      <SectorsSection />
      <BenefitsSection />
      <CtaSection />
      <FaqSection />
    </>
  )
}
