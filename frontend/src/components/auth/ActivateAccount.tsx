import React, { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { z } from 'zod';
import { 
  Shield, 
  Lock, 
  CheckCircle, 
  AlertTriangle,
  Eye,
  EyeOff,
  QrCode,
  Copy,
  Download
} from 'lucide-react';
import { Form, FormField, SubmitButton } from '../common/Form';
import { useToast, ToastContainer } from '../common/Toast';
import { cn } from '../../utils/cn';

// Schémas de validation
const passwordSchema = z.object({
  password: z.string()
    .min(8, 'Le mot de passe doit contenir au moins 8 caractères')
    .regex(/[A-Z]/, 'Le mot de passe doit contenir au moins une majuscule')
    .regex(/[a-z]/, 'Le mot de passe doit contenir au moins une minuscule')
    .regex(/[0-9]/, 'Le mot de passe doit contenir au moins un chiffre')
    .regex(/[^A-Za-z0-9]/, 'Le mot de passe doit contenir au moins un caractère spécial'),
  confirmPassword: z.string()
}).refine((data) => data.password === data.confirmPassword, {
  message: "Les mots de passe ne correspondent pas",
  path: ["confirmPassword"]
});

const twoFASchema = z.object({
  totpCode: z.string().length(6, 'Le code TOTP doit contenir 6 chiffres')
});

type Step = 'password' | 'twofa' | 'complete';

const ActivateAccount: React.FC = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { toasts, showSuccess, showError } = useToast();
  
  const [currentStep, setCurrentStep] = useState<Step>('password');
  const [isLoading, setIsLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [showRecoveryCodes, setShowRecoveryCodes] = useState(false);
  
  // États pour la 2FA
  const [recoveryCodes] = useState<string[]>([]);
  const [enable2FA, setEnable2FA] = useState(true);

  useEffect(() => {
    const tokenParam = searchParams.get('token');
    if (!tokenParam) {
      showError('Erreur', 'Token d\'activation manquant');
      navigate('/login');
      return;
    }
  }, [searchParams, navigate, showError]);

  const handlePasswordSubmit = async (_data: { password: string; confirmPassword: string }) => {
    try {
      setIsLoading(true);
      
      // Ici, vous appelleriez l'API pour valider le mot de passe
      // await authService.activateAccount(token, data.password);
      
      showSuccess('Succès', 'Mot de passe défini avec succès');
      setCurrentStep('twofa');
    } catch (error) {
      console.error('Erreur lors de la définition du mot de passe:', error);
      showError('Erreur', 'Impossible de définir le mot de passe');
    } finally {
      setIsLoading(false);
    }
  };

  const handleTwoFASubmit = async (_data: { totpCode: string }) => {
    try {
      setIsLoading(true);
      
      // Ici, vous appelleriez l'API pour valider la 2FA
      // await authService.verifyTwoFA(token, data.totpCode);
      
      showSuccess('Succès', 'Compte activé avec succès !');
      setCurrentStep('complete');
      
      // Rediriger vers la page de connexion après un délai
      setTimeout(() => {
        navigate('/login');
      }, 3000);
    } catch (error) {
      console.error('Erreur lors de la validation de la 2FA:', error);
      showError('Erreur', 'Code TOTP invalide');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSkip2FA = () => {
    setEnable2FA(false);
    setCurrentStep('complete');
    showSuccess('Succès', 'Compte activé avec succès !');
    
    setTimeout(() => {
      navigate('/login');
    }, 3000);
  };

  const copyRecoveryCodes = () => {
    const codesText = recoveryCodes.join('\n');
    navigator.clipboard.writeText(codesText);
    showSuccess('Succès', 'Codes de secours copiés dans le presse-papiers');
  };

  const downloadRecoveryCodes = () => {
    const codesText = recoveryCodes.join('\n');
    const blob = new Blob([codesText], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'codes-de-secours.txt';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    showSuccess('Succès', 'Codes de secours téléchargés');
  };

  const getPasswordStrength = (password: string) => {
    let score = 0;
    if (password.length >= 8) score++;
    if (/[A-Z]/.test(password)) score++;
    if (/[a-z]/.test(password)) score++;
    if (/[0-9]/.test(password)) score++;
    if (/[^A-Za-z0-9]/.test(password)) score++;
    
    if (score <= 2) return { level: 'weak', color: 'bg-red-500', text: 'Faible' };
    if (score <= 3) return { level: 'medium', color: 'bg-yellow-500', text: 'Moyen' };
    if (score <= 4) return { level: 'good', color: 'bg-blue-500', text: 'Bon' };
    return { level: 'strong', color: 'bg-green-500', text: 'Fort' };
  };

  const renderPasswordStep = () => (
    <div className="space-y-6">
      <div className="text-center">
        <Shield className="h-16 w-16 text-signal-teal mx-auto mb-4" />
        <h2 className="text-2xl font-semibold text-gray-900 mb-2">
          Définir votre mot de passe
        </h2>
        <p className="text-gray-600">
          Choisissez un mot de passe sécurisé pour votre compte
        </p>
      </div>

      <Form
        schema={passwordSchema}
        onSubmit={handlePasswordSubmit}
      >
        <div className="relative">
          <FormField
            name="password"
            label="Nouveau mot de passe"
            type={showPassword ? 'text' : 'password'}
            placeholder="Entrez votre nouveau mot de passe"
            required
          />
          <div className="absolute inset-y-0 right-0 pr-3 flex items-center">
            <button
              type="button"
              onClick={() => setShowPassword(!showPassword)}
              className="text-gray-400 hover:text-gray-600"
            >
              {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
            </button>
          </div>
        </div>

        {/* Indicateur de force du mot de passe */}
        <div className="space-y-2">
          <div className="flex items-center justify-between text-sm">
            <span className="text-gray-600">Force du mot de passe</span>
            <span className="font-medium text-gray-900">
              {getPasswordStrength('').text}
            </span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div className={cn(
              'h-2 rounded-full transition-all duration-300',
              getPasswordStrength('').color
            )} style={{ width: '0%' }}></div>
          </div>
        </div>

        <div className="relative">
          <FormField
            name="confirmPassword"
            label="Confirmer le mot de passe"
            type={showConfirmPassword ? 'text' : 'password'}
            placeholder="Confirmez votre mot de passe"
            required
          />
          <div className="absolute inset-y-0 right-0 pr-3 flex items-center">
            <button
              type="button"
              onClick={() => setShowConfirmPassword(!showConfirmPassword)}
              className="text-gray-400 hover:text-gray-600"
            >
              {showConfirmPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
            </button>
          </div>
        </div>

        <SubmitButton isLoading={isLoading} className="w-full">
          <Lock className="h-4 w-4" />
          Définir le mot de passe
        </SubmitButton>
      </Form>

      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <div className="flex items-start">
          <AlertTriangle className="h-5 w-5 text-blue-600 mr-3 mt-0.5" />
          <div className="text-sm text-blue-800">
            <p className="font-medium">Exigences de sécurité</p>
            <ul className="mt-2 space-y-1">
              <li>• Au moins 8 caractères</li>
              <li>• Au moins une majuscule</li>
              <li>• Au moins une minuscule</li>
              <li>• Au moins un chiffre</li>
              <li>• Au moins un caractère spécial</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );

  const renderTwoFAStep = () => (
    <div className="space-y-6">
      <div className="text-center">
        <QrCode className="h-16 w-16 text-signal-teal mx-auto mb-4" />
        <h2 className="text-2xl font-semibold text-gray-900 mb-2">
          Configurer l'authentification à deux facteurs
        </h2>
        <p className="text-gray-600">
          Scannez le QR code avec votre application d'authentification
        </p>
      </div>

      <div className="bg-white rounded-2xl border shadow-sm p-6">
        <div className="text-center space-y-4">
          {/* QR Code */}
          <div className="bg-gray-100 rounded-lg p-8 inline-block">
            <QrCode className="h-32 w-32 text-gray-400" />
            <p className="text-sm text-gray-500 mt-2">QR Code à scanner</p>
          </div>

          {/* Instructions */}
          <div className="text-left space-y-3">
            <h3 className="font-medium text-gray-900">Instructions :</h3>
            <ol className="list-decimal list-inside space-y-2 text-sm text-gray-600">
              <li>Téléchargez une application d'authentification (Google Authenticator, Authy, etc.)</li>
              <li>Scannez le QR code ci-dessus</li>
              <li>Entrez le code à 6 chiffres généré par l'application</li>
            </ol>
          </div>

          {/* Codes de secours */}
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <h3 className="font-medium text-gray-900">Codes de secours</h3>
              <button
                type="button"
                onClick={() => setShowRecoveryCodes(!showRecoveryCodes)}
                className="text-signal-teal hover:text-signal-teal-dark text-sm font-medium"
              >
                {showRecoveryCodes ? 'Masquer' : 'Afficher'}
              </button>
            </div>
            
            {showRecoveryCodes && (
              <div className="bg-gray-50 rounded-lg p-4 space-y-3">
                <div className="grid grid-cols-2 gap-2">
                  {recoveryCodes.map((code, index) => (
                    <div key={index} className="font-mono text-sm bg-white px-3 py-2 rounded border text-center">
                      {code}
                    </div>
                  ))}
                </div>
                <div className="flex gap-2">
                  <button
                    type="button"
                    onClick={copyRecoveryCodes}
                    className="flex-1 inline-flex items-center justify-center gap-2 rounded-lg px-3 py-2 text-sm font-medium bg-gray-600 text-white hover:bg-gray-700 transition-colors"
                  >
                    <Copy className="h-4 w-4" />
                    Copier
                  </button>
                  <button
                    type="button"
                    onClick={downloadRecoveryCodes}
                    className="flex-1 inline-flex items-center justify-center gap-2 rounded-lg px-3 py-2 text-sm font-medium bg-blue-600 text-white hover:bg-blue-700 transition-colors"
                  >
                    <Download className="h-4 w-4" />
                    Télécharger
                  </button>
                </div>
                <p className="text-xs text-gray-500 text-center">
                  Conservez ces codes en lieu sûr. Ils vous permettront d'accéder à votre compte si vous perdez votre appareil.
                </p>
              </div>
            )}
          </div>
        </div>
      </div>

      <Form
        schema={twoFASchema}
        onSubmit={handleTwoFASubmit}
      >
        <FormField
          name="totpCode"
          label="Code d'authentification"
          placeholder="000000"
          required
          helpText="Entrez le code à 6 chiffres généré par votre application d'authentification"
        />

        <div className="space-y-3">
          <SubmitButton isLoading={isLoading} className="w-full">
            <CheckCircle className="h-4 w-4" />
            Valider et activer le compte
          </SubmitButton>
          
          <button
            type="button"
            onClick={handleSkip2FA}
            className="w-full inline-flex items-center justify-center gap-2 rounded-xl px-4 py-2 text-sm font-medium text-gray-600 bg-gray-100 hover:bg-gray-200 transition-colors"
          >
            Passer cette étape pour l'instant
          </button>
        </div>
      </Form>
    </div>
  );

  const renderCompleteStep = () => (
    <div className="text-center space-y-6">
      <CheckCircle className="h-16 w-16 text-green-500 mx-auto" />
      <h2 className="text-2xl font-semibold text-gray-900">
        Compte activé avec succès !
      </h2>
      <p className="text-gray-600">
        Votre compte a été activé et configuré. Vous allez être redirigé vers la page de connexion.
      </p>
      
      <div className="bg-green-50 border border-green-200 rounded-lg p-4">
        <div className="flex items-start">
          <CheckCircle className="h-5 w-5 text-green-600 mr-3 mt-0.5" />
          <div className="text-sm text-green-800">
            <p className="font-medium">Prochaines étapes :</p>
            <ul className="mt-2 space-y-1">
              <li>• Connectez-vous avec votre email et votre nouveau mot de passe</li>
              {enable2FA && <li>• Utilisez votre application d'authentification pour la 2FA</li>}
              <li>• Conservez vos codes de secours en lieu sûr</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );

  const renderStepContent = () => {
    switch (currentStep) {
      case 'password':
        return renderPasswordStep();
      case 'twofa':
        return renderTwoFAStep();
      case 'complete':
        return renderCompleteStep();
      default:
        return null;
    }
  };

  const getStepProgress = () => {
    switch (currentStep) {
      case 'password': return 33;
      case 'twofa': return 66;
      case 'complete': return 100;
      default: return 0;
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-md w-full space-y-8">
        {/* Barre de progression */}
        <div className="space-y-2">
          <div className="flex items-center justify-between text-sm">
            <span className="text-gray-600">Progression</span>
            <span className="font-medium text-gray-900">{getStepProgress()}%</span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div 
              className="bg-teal-500 h-2 rounded-full transition-all duration-500"
              style={{ width: `${getStepProgress()}%` }}
            ></div>
          </div>
        </div>

        {/* Contenu principal */}
        <div className="bg-white rounded-2xl border shadow-sm p-8">
          {renderStepContent()}
        </div>
      </div>

      {/* Container des toasts */}
      <ToastContainer toasts={toasts} position="top-center" />
    </div>
  );
};

export default ActivateAccount;
