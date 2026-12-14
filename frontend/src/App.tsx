import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from '@/contexts/AuthContext';
import { WeighingProvider } from '@/contexts/WeighingContext';
import { TenantProvider } from '@/contexts/TenantContext';
import { NotificationProvider } from '@/contexts/NotificationContext';
import { ConnectionProvider } from '@/contexts/ConnectionContext';
import Layout from './components/Layout';
import SessionInitializer from './components/SessionInitializer';
import LoginPage from './pages/LoginPage';
import TwoFactorPage from './pages/TwoFactorPage';
import ForgotPasswordPage from './pages/ForgotPasswordPage';
import DashboardPage from './pages/DashboardPage';
import WeighingPage from './pages/WeighingPage';
import QualityAnalysisPage from './pages/QualityAnalysisPage';
import StockManagementPage from './pages/StockManagementPage';
import NouvellePeseePage from './pages/NouvellePeseePage';
import NouvelleOperationPage from './pages/NouvelleOperationPage';
import TicketsPage from './pages/TicketsPage';
import QualityPage from './pages/QualityPage';
import StocksPage from './pages/StocksPage';
import UsersPage from './pages/UsersPage';
import HistoryPage from './pages/HistoryPage';
import StatisticsPage from './pages/StatisticsPage';
import SettingsPage from './pages/SettingsPage';
import ActiveSessionsPage from './pages/ActiveSessionsPage';
import ChangePasswordPage from './pages/ChangePasswordPage';
import AdministrationPage from './pages/AdministrationPage';
import OperationsHubPage from './pages/hubs/OperationsHubPage';
import CommerceHubPage from './pages/hubs/CommerceHubPage';
import ReferentielsHubPage from './pages/hubs/ReferentielsHubPage';
import PilotageHubPage from './pages/hubs/PilotageHubPage';
import AdministrationHubPage from './pages/hubs/AdministrationHubPage';
import SaasHubPage from './pages/hubs/SaasHubPage';
import ReferentielsDetailPage from './pages/ReferentielsDetailPage';
import MultiSitePage from './pages/MultiSitePage';
import TenantManagementPage from './pages/TenantManagementPage';
import MultiSiteTenantPage from './pages/MultiSiteTenantPage';
import OfflineManagementPage from './pages/OfflineManagementPage';
import LoadingSpinner from './components/LoadingSpinner';

// Composants offline
import { OfflineIndicator } from '@/components/OfflineIndicator';
import { SyncNotification } from '@/components/OfflineIndicator';
import { SyncModal, useSyncModal } from '@/components/SyncModal';
import { backgroundSyncService } from '@/services/backgroundSyncService';
import ConnectionDebug from '@/components/ConnectionDebug';

import CreateUser from './components/administration/CreateUser';
import UserDetail from './components/administration/UserDetail';
import ApiDiagnostic from './components/administration/ApiDiagnostic';
import SimpleAssignTest from './components/administration/SimpleAssignTest';
import DevConfig from './components/administration/DevConfig';
import UserSessionConfigPage from './pages/UserSessionConfigPage';
import PontsBasculeConfigPage from './pages/PontsBasculeConfigPage';
import PermissionManagementPage from './pages/PermissionManagementPage';
import CampagnesPage from './pages/CampagnesPage';
import LotsPage from './pages/LotsPage';
import NouveauLotPage from './pages/NouveauLotPage';
import WeighingPathsListPage from './pages/WeighingPathsListPage';
import WeighingPathEditorPage from './pages/WeighingPathEditorPage';
import TransfersPage from './pages/TransfersPage';
import SalesDossiersPage from './pages/SalesDossiersPage';
import LotStockPage from './pages/LotStockPage';
import TraceabilityDashboardPage from './pages/TraceabilityDashboardPage';
import ErrorBoundary from './components/ErrorBoundary';

// Composant ProtectedRoute déplacé après la définition d'AppContent

const AppContent: React.FC = () => {
  return (
    <Router>
      <Routes>
        {/* Public routes */}
        <Route path="/login" element={<LoginPage />} />
        <Route path="/2fa" element={<TwoFactorPage />} />
        <Route path="/forgot-password" element={<ForgotPasswordPage />} />
        
        {/* Protected routes */}
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={
          <ProtectedRoute>
            <Layout>
              <DashboardPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/weighing" element={
          <ProtectedRoute>
            <Layout>
              <WeighingPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/quality-analysis" element={
          <ProtectedRoute>
            <Layout>
              <QualityAnalysisPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/stock-management" element={
          <ProtectedRoute>
            <Layout>
              <StockManagementPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/operations/nouvelle" element={
          <ProtectedRoute>
            <Layout>
              <NouvelleOperationPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/nouvelle-pesee" element={
          <ProtectedRoute>
            <Layout>
              <NouvellePeseePage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/tickets" element={
          <ProtectedRoute>
            <Layout>
              <TicketsPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/quality" element={
          <ProtectedRoute>
            <Layout>
              <QualityPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/stocks" element={
          <ProtectedRoute>
            <Layout>
              <StocksPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/lots" element={
          <ProtectedRoute>
            <Layout>
              <LotsPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/lots/nouveau" element={
          <ProtectedRoute>
            <Layout>
              <NouveauLotPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/lots/:id" element={
          <ProtectedRoute>
            <Layout>
              <LotsPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/stocks-lot" element={
          <ProtectedRoute>
            <Layout>
              <LotStockPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/transferts" element={
          <ProtectedRoute>
            <Layout>
              <TransfersPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/commerce/ventes" element={
          <ProtectedRoute>
            <Layout>
              <SalesDossiersPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/commerce/ventes/:id" element={
          <ProtectedRoute>
            <Layout>
              <SalesDossiersPage />
            </Layout>
          </ProtectedRoute>
        } />
        {/* Liste et création/édition sur des routes distinctes (pas de formulaire sur la liste) */}
        <Route path="/administration/parcours/nouveau" element={
          <ProtectedRoute>
            <Layout>
              <WeighingPathEditorPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/administration/parcours/:id" element={
          <ProtectedRoute>
            <Layout>
              <WeighingPathEditorPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/administration/parcours" element={
          <ProtectedRoute>
            <Layout>
              <WeighingPathsListPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/pilotage/tracabilite" element={
          <ProtectedRoute>
            <Layout>
              <TraceabilityDashboardPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/users" element={
          <ProtectedRoute>
            <Layout>
              <UsersPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/history" element={
          <ProtectedRoute>
            <Layout>
              <HistoryPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/statistics" element={
          <ProtectedRoute>
            <Layout>
              <StatisticsPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/settings" element={
          <ProtectedRoute>
            <Layout>
              <SettingsPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/campagnes" element={
          <ProtectedRoute>
            <Layout>
              <CampagnesPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/active-sessions" element={
          <ProtectedRoute>
            <Layout>
              <ActiveSessionsPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/change-password" element={
          <ProtectedRoute>
            <Layout>
              <ChangePasswordPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/operations" element={
          <ProtectedRoute>
            <Layout>
              <OperationsHubPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/commerce" element={
          <ProtectedRoute>
            <Layout>
              <CommerceHubPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/referentiels" element={
          <ProtectedRoute>
            <Layout>
              <ReferentielsHubPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/referentiels/:slug" element={
          <ProtectedRoute>
            <Layout>
              <ReferentielsDetailPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/pilotage" element={
          <ProtectedRoute>
            <Layout>
              <PilotageHubPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/saas" element={
          <ProtectedRoute>
            <Layout>
              <SaasHubPage />
            </Layout>
          </ProtectedRoute>
        } />
        {/* Ancienne page référentiels (master data) — redirection douce */}
        <Route path="/administration/master-data" element={
          <ProtectedRoute>
            <Layout>
              <AdministrationPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/administration" element={
          <ProtectedRoute>
            <Layout>
              <AdministrationHubPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/multi-site" element={
          <ProtectedRoute>
            <Layout>
              <MultiSitePage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/tenant-management" element={
          <ProtectedRoute>
            <Layout>
              <TenantManagementPage />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/multi-site-tenant" element={
          <ProtectedRoute>
            <Layout>
              <MultiSiteTenantPage />
            </Layout>
          </ProtectedRoute>
        } />
        
        {/* User Management Routes */}
        <Route path="/administration/create-user" element={
          <ProtectedRoute>
            <Layout>
              <CreateUser />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/administration/user/:userId" element={
          <ProtectedRoute>
            <Layout>
              <UserDetail />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/administration/user/:userId/edit" element={
          <ProtectedRoute>
            <Layout>
              <UserDetail />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/administration/user/:userId/sessions" element={
          <ProtectedRoute>
            <Layout>
              <UserSessionConfigPage />
            </Layout>
          </ProtectedRoute>
        } />
       
        <Route path="/administration/api-diagnostic" element={
          <ProtectedRoute>
            <Layout>
              <ApiDiagnostic />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/administration/simple-assign-test" element={
          <ProtectedRoute>
            <Layout>
              <SimpleAssignTest />
            </Layout>
          </ProtectedRoute>
        } />
        <Route path="/administration/dev-config" element={
          <ProtectedRoute>
            <Layout>
              <DevConfig />
            </Layout>
          </ProtectedRoute>
        } />
       
        
        {/* Configuration des Ponts Bascule */}
        <Route path="/config/ponts-bascule" element={
          <ProtectedRoute>
            <Layout>
              <PontsBasculeConfigPage />
            </Layout>
          </ProtectedRoute>
        } />
        
        {/* Gestion des Permissions */}
        <Route path="/permission-management" element={
          <ProtectedRoute>
            <Layout>
              <PermissionManagementPage />
            </Layout>
          </ProtectedRoute>
        } />

        {/* Gestion Offline */}
        <Route path="/offline-management" element={
          <ProtectedRoute>
            <Layout>
              <OfflineManagementPage />
            </Layout>
          </ProtectedRoute>
        } />


            {/* Catch all route */}
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </Router>
  );
};

const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated, isLoading } = useAuth();
  
  if (isLoading) {
    return <LoadingSpinner />;
  }
  
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  
  return <>{children}</>;
};

const App: React.FC = () => {
  const { isOpen, openSyncModal, closeSyncModal, handleSyncComplete } = useSyncModal();

  // Initialiser le service de synchronisation en arrière-plan
  React.useEffect(() => {
    // Démarrer la synchronisation automatique
    backgroundSyncService.start();

    const handleRequestSync = () => {
      openSyncModal(true);
    };

    const handleOpenOfflineManagement = () => {
      window.location.href = '/offline-management';
    };

    window.addEventListener('request-sync', handleRequestSync);
    window.addEventListener('open-offline-management', handleOpenOfflineManagement);

    return () => {
      window.removeEventListener('request-sync', handleRequestSync);
      window.removeEventListener('open-offline-management', handleOpenOfflineManagement);
    };
  }, [openSyncModal]);

  return (
    <ErrorBoundary>
      <ConnectionProvider>
        <AuthProvider>
          <TenantProvider>
            <WeighingProvider>
              <NotificationProvider>
                <SessionInitializer>
                  {/* Composants offline globaux */}
                  <OfflineIndicator />
                  <SyncNotification />
                  
                  <AppContent />
                  
                  {/* Modal de synchronisation */}
                  <SyncModal
                    isOpen={isOpen}
                    onClose={closeSyncModal}
                    onSyncComplete={handleSyncComplete}
                  />
                  
                  {/* Debug de connexion */}
                  <ConnectionDebug />
                </SessionInitializer>
              </NotificationProvider>
            </WeighingProvider>
          </TenantProvider>
        </AuthProvider>
      </ConnectionProvider>
    </ErrorBoundary>
  );
};

export default App;
