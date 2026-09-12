import React, { useState, useEffect } from 'react';
import authService from '../services/auth';
import { TwoFactorVerifyRequest, UserProfile } from '../types';

interface TwoFactorVerificationProps {
  userId: number;
  email: string;
  onVerificationSuccess: (data: any) => void;
  onCancel: () => void;
}

const TwoFactorVerification: React.FC<TwoFactorVerificationProps> = ({
  userId,
  email,
  onVerificationSuccess,
  onCancel
}) => {
  const [code, setCode] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [countdown, setCountdown] = useState(0);
  const [userProfile, setUserProfile] = useState<UserProfile | null>(null);

  useEffect(() => {
    // Récupère le profil utilisateur au chargement
    const fetchUserProfile = async () => {
      try {
        const profile = await authService.getUserProfile();
        console.log(profile);
        
        setUserProfile(profile);
      } catch (err) {
        console.error('Erreur lors de la récupération du profil:', err);
      }
    };

    fetchUserProfile();
  }, [userId]);

  useEffect(() => {
    if (countdown > 0) {
      const timer = setTimeout(() => setCountdown(countdown - 1), 1000);
      return () => clearTimeout(timer);
    }
  }, [countdown]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!code.trim()) {
      setError('Veuillez saisir le code de vérification');
      return;
    }

    setIsLoading(true);
    setError('');

    try {
      const data: TwoFactorVerifyRequest = {
        code: code.trim()
      };

      const response = await authService.verifyTwoFactor(data);
      
      if (response.success && response.data?.access_token) {
        setSuccess('Vérification réussie !');
        // Stocke les tokens
        authService.setAccessToken(response.data.access_token);
        authService.setRefreshToken(response.data.refresh_token);
        
        // Appelle le callback de succès
        setTimeout(() => {
          onVerificationSuccess(response.data);
        }, 1000);
      } else {
        setError(response.message || 'Erreur lors de la vérification');
      }
    } catch (err: any) {
      setError(err.response?.data?.message || 'Erreur lors de la vérification');
    } finally {
      setIsLoading(false);
    }
  };

  const handleResendCode = async () => {
    if (countdown > 0) return;

    setIsLoading(true);
    setError('');

    try {
      const response = await authService.resendVerificationCode({ email });
      
      if (response.success) {
        setSuccess('Nouveau code envoyé avec succès');
        setCountdown(60); // 60 secondes de délai
        setCode(''); // Vide le champ de code
      } else {
        setError(response.message || 'Erreur lors de l\'envoi du code');
      }
    } catch (err: any) {
      setError(err.response?.data?.message || 'Erreur lors de l\'envoi du code');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="max-w-md mx-auto bg-white rounded-lg shadow-md p-6">
      <div className="text-center mb-6">
        <h2 className="text-2xl font-bold text-gray-900 mb-2">
          Vérification requise
        </h2>
        
        {/* Affichage des vraies informations utilisateur */}
        {userProfile && (
          <div className="mb-4 p-3 bg-blue-50 border border-blue-200 rounded-lg">
            <p className="text-sm text-blue-800 mb-1">
              <strong>Utilisateur :</strong> {userProfile.first_name} {userProfile.last_name}
            </p>
            <p className="text-sm text-blue-800">
              <strong>Email :</strong> {userProfile.email}
            </p>
            {(userProfile as any).two_factor_status?.is_enabled && (
              <p className="text-xs text-blue-600 mt-1">
                🔐 Authentification à deux facteurs activée
              </p>
            )}
          </div>
        )}
        
        <p className="text-gray-600">
          Nous avons envoyé un code de vérification à <strong>{email}</strong>
        </p>
      </div>

      {error && (
        <div className="mb-4 p-3 bg-red-100 border border-red-400 text-red-700 rounded">
          {error}
        </div>
      )}

      {success && (
        <div className="mb-4 p-3 bg-green-100 border border-green-400 text-green-700 rounded">
          {success}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label htmlFor="code" className="block text-sm font-medium text-gray-700 mb-2">
            Code de vérification
          </label>
          <input
            type="text"
            id="code"
            value={code}
            onChange={(e) => setCode(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            placeholder="123456"
            maxLength={6}
            disabled={isLoading}
          />
        </div>

        <div className="flex space-x-3">
          <button
            type="submit"
            disabled={isLoading || !code.trim()}
            className="flex-1 bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isLoading ? 'Vérification...' : 'Vérifier'}
          </button>
          
          <button
            type="button"
            onClick={onCancel}
            disabled={isLoading}
            className="px-4 py-2 border border-gray-300 text-gray-700 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-gray-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Annuler
          </button>
        </div>
      </form>

      <div className="mt-6 text-center">
        <button
          onClick={handleResendCode}
          disabled={countdown > 0 || isLoading}
          className="text-blue-600 hover:text-blue-800 text-sm disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {countdown > 0 
            ? `Renvoyer le code dans ${countdown}s` 
            : 'Renvoyer le code'
          }
        </button>
      </div>

      <div className="mt-4 text-xs text-gray-500 text-center">
        <p>Le code expire dans 15 minutes</p>
        <p>Vérifiez votre dossier spam si vous ne recevez pas l'email</p>
      </div>
    </div>
  );
};

export default TwoFactorVerification;
