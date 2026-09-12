// Configuration email pour l'application
export const EMAIL_CONFIG = {
  // Configuration pour le développement (Mailhog)
  DEVELOPMENT: {
    host: 'localhost',
    port: 1025,
    secure: false,
    ignoreTLS: true,
    user: '',
    pass: '',
    from: 'noreply@pontbascule.com'
  },

  // Configuration pour la production (SMTP réel)
  PRODUCTION: {
    host: 'smtp.gmail.com', // ou votre serveur SMTP
    port: 587,
    secure: false,
    ignoreTLS: false,
    user: (import.meta as any).env.VITE_EMAIL_USER || '',
    pass: (import.meta as any).env.VITE_EMAIL_PASS || '',
    from: (import.meta as any).env.VITE_EMAIL_FROM || 'noreply@pontbascule.com'
  },

  // Configuration actuelle basée sur l'environnement
  CURRENT: (import.meta as any).env.MODE === 'production' 
    ? 'PRODUCTION' 
    : 'DEVELOPMENT',

  // URLs d'activation
  ACTIVATION: {
    BASE_URL: (import.meta as any).env.VITE_APP_URL || 'http://localhost:3000',
    PATH: '/activate',
    EXPIRES_IN: '24 heures'
  },

  // Templates
  TEMPLATES: {
    ACTIVATION: {
      subject: 'Activation de votre compte - Pesacore',
      expiresIn: '24 heures'
    },
    NOTIFICATION: {
      subject: 'Notification - Pesacore'
    }
  }
};

// Fonction pour obtenir la configuration email actuelle
export function getEmailConfig() {
  const env = (import.meta as any).env.MODE || 'development';
  return env === 'production' ? EMAIL_CONFIG.PRODUCTION : EMAIL_CONFIG.DEVELOPMENT;
}

// Fonction pour construire l'URL d'activation
export function buildActivationUrl(token: string): string {
  const baseUrl = EMAIL_CONFIG.ACTIVATION.BASE_URL;
  const path = EMAIL_CONFIG.ACTIVATION.PATH;
  return `${baseUrl}${path}?token=${token}`;
}
