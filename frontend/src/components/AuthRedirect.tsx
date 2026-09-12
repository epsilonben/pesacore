import React, { useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import authService from '@/services/auth';

interface AuthRedirectProps {
  redirectTo?: string;
  delay?: number;
}

const AuthRedirect: React.FC<AuthRedirectProps> = ({ 
  redirectTo = '/dashboard', 
  delay = 100 
}) => {
  const navigate = useNavigate();
  const hasRedirectedRef = useRef(false);
  const timeoutRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    if (hasRedirectedRef.current) {
      return;
    }

    const performRedirect = () => {
      if (hasRedirectedRef.current) {
        return;
      }

      try {
        if (authService.isAuthenticated()) {
          console.log('🔄 Redirection automatique vers:', redirectTo);
          hasRedirectedRef.current = true;
          navigate(redirectTo, { replace: true });
        }
      } catch (error) {
        console.error('❌ Erreur lors de la redirection:', error);
      }
    };

    timeoutRef.current = setTimeout(performRedirect, delay);

    return () => {
      if (timeoutRef.current) {
        clearTimeout(timeoutRef.current);
      }
    };
  }, [navigate, redirectTo, delay]);

  return null;
};

export default AuthRedirect;
