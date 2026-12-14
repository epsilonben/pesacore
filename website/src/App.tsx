import { Route, Routes } from 'react-router-dom'
import { PublicLayout } from '@/components/layout/PublicLayout'
import { HomePage } from '@/pages/HomePage'
import { PlatformPage } from '@/pages/PlatformPage'
import { FeaturesPage } from '@/pages/FeaturesPage'
import { SectorsPage } from '@/pages/SectorsPage'
import { HowItWorksPage } from '@/pages/HowItWorksPage'
import { ResourcesPage } from '@/pages/ResourcesPage'
import { AboutPage } from '@/pages/AboutPage'
import { ContactPage } from '@/pages/ContactPage'
import { AccessRequestPage } from '@/pages/AccessRequestPage'
import { AccessConfirmationPage } from '@/pages/AccessConfirmationPage'
import { LegalNoticePage, PrivacyPage, TermsPage } from '@/pages/LegalPages'
import { NotFoundPage } from '@/pages/NotFoundPage'

export default function App() {
  return (
    <Routes>
      <Route element={<PublicLayout />}>
        <Route index element={<HomePage />} />
        <Route path="plateforme" element={<PlatformPage />} />
        <Route path="fonctionnalites" element={<FeaturesPage />} />
        <Route path="secteurs" element={<SectorsPage />} />
        <Route path="comment-ca-marche" element={<HowItWorksPage />} />
        <Route path="ressources" element={<ResourcesPage />} />
        <Route path="a-propos" element={<AboutPage />} />
        <Route path="contact" element={<ContactPage />} />
        <Route path="demander-un-acces" element={<AccessRequestPage />} />
        <Route path="demander-un-acces/confirmation" element={<AccessConfirmationPage />} />
        <Route path="mentions-legales" element={<LegalNoticePage />} />
        <Route path="confidentialite" element={<PrivacyPage />} />
        <Route path="conditions" element={<TermsPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  )
}
