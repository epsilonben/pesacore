# Configuration Email pour l'envoi de tickets
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'

# Configuration Gmail (recommandée pour les tests)
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = env('EMAIL_HOST_USER', default='')  # Votre email Gmail
EMAIL_HOST_PASSWORD = env('EMAIL_HOST_PASSWORD', default='')  # Mot de passe d'application Gmail
DEFAULT_FROM_EMAIL = env('DEFAULT_FROM_EMAIL', default='noreply@pontbascule.ci')

# Alternative : Configuration pour un autre fournisseur SMTP
# EMAIL_HOST = 'smtp.office365.com'  # Pour Outlook/Hotmail
# EMAIL_HOST = 'smtp.mailgun.org'     # Pour Mailgun
# EMAIL_HOST = 'smtp.sendgrid.net'   # Pour SendGrid

# Configuration de sécurité pour l'authentification à deux facteurs
TWO_FACTOR_AUTH = {
    'CODE_EXPIRY_MINUTES': 15,  # Expiration du code de vérification
    'MAX_ATTEMPTS_PER_HOUR': 5,  # Nombre maximum de tentatives par heure
    'SUSPICIOUS_ACTIVITY_THRESHOLD': {
        'FAILED_LOGINS': 5,  # Nombre de tentatives échouées avant suspicion
        'DIFFERENT_IPS': 3,  # Nombre d'IPs différentes avant suspicion
    }
}
