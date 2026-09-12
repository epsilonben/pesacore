import React, { useState } from 'react';
import { Mail, Send, TestTube, AlertCircle, CheckCircle } from 'lucide-react';
import emailService from '../../services/email';
import { EMAIL_CONFIG } from '../../config/email';

const EmailTest: React.FC = () => {
  const [isLoading, setIsLoading] = useState(false);
  const [testResult, setTestResult] = useState<{
    type: 'success' | 'error' | 'info' | null;
    message: string;
  } | null>(null);
  const [testEmail, setTestEmail] = useState('test@example.com');

  const testEmailConnection = async () => {
    setIsLoading(true);
    setTestResult(null);

    try {
      const isConnected = await emailService.testConnection();
      
      if (isConnected) {
        setTestResult({
          type: 'success',
          message: '✅ Connexion email testée avec succès ! Le service est opérationnel.'
        });
      } else {
        setTestResult({
          type: 'error',
          message: '❌ Échec de la connexion email. Vérifiez la configuration.'
        });
      }
    } catch (error) {
      setTestResult({
        type: 'error',
        message: `❌ Erreur lors du test de connexion : ${error}`
      });
    } finally {
      setIsLoading(false);
    }
  };

  const sendTestEmail = async () => {
    setIsLoading(true);
    setTestResult(null);

    try {
      const emailSent = await emailService.sendNotificationEmail(
        testEmail,
        'Test Email - Pesacore',
        `
          <h2>🧪 Test d\'envoi d\'email</h2>
          <p>Ceci est un email de test pour vérifier que le service email fonctionne correctement.</p>
          <p><strong>Timestamp :</strong> ${new Date().toLocaleString('fr-FR')}</p>
          <p><strong>Configuration :</strong> ${EMAIL_CONFIG.CURRENT}</p>
          <hr>
          <p>Si vous recevez cet email, le service est opérationnel ! 🎉</p>
        `
      );

      if (emailSent) {
        setTestResult({
          type: 'success',
          message: `✅ Email de test envoyé avec succès à ${testEmail} !`
        });
      } else {
        setTestResult({
          type: 'error',
          message: '❌ Échec de l\'envoi de l\'email de test.'
        });
      }
    } catch (error) {
      setTestResult({
        type: 'error',
        message: `❌ Erreur lors de l\'envoi de l\'email de test : ${error}`
      });
    } finally {
      setIsLoading(false);
    }
  };

  const sendTestActivationEmail = async () => {
    setIsLoading(true);
    setTestResult(null);

    try {
      const emailSent = await emailService.sendActivationEmailWithUrl(
        'test.user',
        'Utilisateur Test',
        'test_token_123'
      );

      if (emailSent) {
        setTestResult({
          type: 'success',
          message: '✅ Email d\'activation de test envoyé avec succès !'
        });
      } else {
        setTestResult({
          type: 'error',
          message: '❌ Échec de l\'envoi de l\'email d\'activation de test.'
        });
      }
    } catch (error) {
      setTestResult({
        type: 'error',
        message: `❌ Erreur lors de l\'envoi de l\'email d\'activation de test : ${error}`
      });
    } finally {
      setIsLoading(false);
    }
  };

  const getConfigInfo = () => {
    const config = EMAIL_CONFIG.CURRENT === 'PRODUCTION' 
      ? EMAIL_CONFIG.PRODUCTION 
      : EMAIL_CONFIG.DEVELOPMENT;
    
    return {
      environment: EMAIL_CONFIG.CURRENT,
      host: config.host,
      port: config.port,
      secure: config.secure,
      from: config.from
    };
  };

  const configInfo = getConfigInfo();

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-4xl mx-auto">
        <div className="bg-white rounded-2xl border shadow-sm p-6">
          <div className="flex items-center gap-3 mb-6">
            <Mail className="w-8 h-8 text-orange-500" />
            <h1 className="text-2xl font-bold text-gray-900">Test du Service Email</h1>
          </div>

          {/* Configuration actuelle */}
          <div className="mb-8">
            <h2 className="text-lg font-semibold text-gray-800 mb-4">📧 Configuration Actuelle</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="bg-gray-50 rounded-lg p-4">
                <div className="text-sm font-medium text-gray-600">Environnement</div>
                <div className="text-lg font-semibold text-gray-900">{configInfo.environment}</div>
              </div>
              <div className="bg-gray-50 rounded-lg p-4">
                <div className="text-sm font-medium text-gray-600">Serveur SMTP</div>
                <div className="text-lg font-semibold text-gray-900">{configInfo.host}:{configInfo.port}</div>
              </div>
              <div className="bg-gray-50 rounded-lg p-4">
                <div className="bg-gray-50 rounded-lg p-4">
                  <div className="text-sm font-medium text-gray-600">Sécurité</div>
                  <div className="text-lg font-semibold text-gray-900">
                    {configInfo.secure ? 'SSL/TLS' : 'STARTTLS'}
                  </div>
                </div>
              </div>
              <div className="bg-gray-50 rounded-lg p-4">
                <div className="text-sm font-medium text-gray-600">Expéditeur</div>
                <div className="text-lg font-semibold text-gray-900">{configInfo.from}</div>
              </div>
            </div>
          </div>

          {/* Tests */}
          <div className="space-y-6">
            <h2 className="text-lg font-semibold text-gray-800">🧪 Tests Disponibles</h2>

            {/* Test de connexion */}
            <div className="border rounded-lg p-4">
              <h3 className="font-medium text-gray-800 mb-3">Test de Connexion SMTP</h3>
              <p className="text-sm text-gray-600 mb-4">
                Vérifie que le service peut se connecter au serveur SMTP configuré.
              </p>
              <button
                onClick={testEmailConnection}
                disabled={isLoading}
                className="inline-flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium bg-blue-100 text-blue-700 hover:bg-blue-200 border border-blue-300 transition-colors disabled:opacity-50"
              >
                <TestTube className="h-4 w-4" />
                {isLoading ? 'Test en cours...' : 'Tester la connexion'}
              </button>
            </div>

            {/* Test d'envoi d'email simple */}
            <div className="border rounded-lg p-4">
              <h3 className="font-medium text-gray-800 mb-3">Test d'Envoi d'Email Simple</h3>
              <p className="text-sm text-gray-600 mb-4">
                Envoie un email de test pour vérifier que l'envoi fonctionne.
              </p>
              <div className="flex gap-3 items-end">
                <div className="flex-1">
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Email de test
                  </label>
                  <input
                    type="email"
                    value={testEmail}
                    onChange={(e) => setTestEmail(e.target.value)}
                    placeholder="test@example.com"
                    className="w-full rounded-lg border px-3 py-2 text-sm focus:ring-2 focus:ring-blue-500/40 focus:border-blue-500"
                  />
                </div>
                <button
                  onClick={sendTestEmail}
                  disabled={isLoading}
                  className="inline-flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium bg-green-100 text-green-700 hover:bg-green-200 border border-green-300 transition-colors disabled:opacity-50"
                >
                  <Send className="h-4 w-4" />
                  {isLoading ? 'Envoi...' : 'Envoyer'}
                </button>
              </div>
            </div>

            {/* Test d'email d'activation */}
            <div className="border rounded-lg p-4">
              <h3 className="font-medium text-gray-800 mb-3">Test d'Email d'Activation</h3>
              <p className="text-sm text-gray-600 mb-4">
                Teste l'envoi d'un email d'activation avec le template complet.
              </p>
              <button
                onClick={sendTestActivationEmail}
                disabled={isLoading}
                className="inline-flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium bg-orange-100 text-orange-700 hover:bg-orange-200 border border-orange-300 transition-colors disabled:opacity-50"
              >
                <Mail className="h-4 w-4" />
                {isLoading ? 'Envoi...' : 'Tester l\'activation'}
              </button>
            </div>
          </div>

          {/* Résultats des tests */}
          {testResult && (
            <div className={`mt-6 p-4 rounded-lg border ${
              testResult.type === 'success' ? 'bg-green-50 border-green-200' :
              testResult.type === 'error' ? 'bg-red-50 border-red-200' :
              'bg-blue-50 border-blue-200'
            }`}>
              <div className="flex items-start gap-3">
                {testResult.type === 'success' ? (
                  <CheckCircle className="h-5 w-5 text-green-600 mt-0.5" />
                ) : testResult.type === 'error' ? (
                  <AlertCircle className="h-5 w-5 text-red-600 mt-0.5" />
                ) : (
                  <TestTube className="h-5 w-5 text-blue-600 mt-0.5" />
                )}
                <div className="text-sm">
                  <div className={`font-medium ${
                    testResult.type === 'success' ? 'text-green-800' :
                    testResult.type === 'error' ? 'text-red-800' :
                    'text-blue-800'
                  }`}>
                    {testResult.message}
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Instructions */}
          <div className="mt-8 p-4 bg-blue-50 border border-blue-200 rounded-lg">
            <h3 className="font-medium text-blue-800 mb-2">💡 Instructions</h3>
            <div className="text-sm text-blue-700 space-y-2">
              <p><strong>Pour le développement :</strong> Utilisez Mailhog sur le port 1025 pour capturer les emails.</p>
              <p><strong>Pour la production :</strong> Configurez un vrai serveur SMTP (Gmail, SendGrid, etc.).</p>
              <p><strong>Variables d'environnement :</strong> VITE_EMAIL_HOST, VITE_EMAIL_PORT, VITE_EMAIL_USER, VITE_EMAIL_PASS</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default EmailTest;
