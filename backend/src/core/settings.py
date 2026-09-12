# Configuration Email pour l'authentification à deux facteurs
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = env('EMAIL_HOST', default='smtp.gmail.com')
EMAIL_PORT = env.int('EMAIL_PORT', default=587)
EMAIL_USE_TLS = env.bool('EMAIL_USE_TLS', default=True)
EMAIL_HOST_USER = env('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = env('EMAIL_HOST_PASSWORD', default='')
DEFAULT_FROM_EMAIL = env('DEFAULT_FROM_EMAIL', default='noreply@pontbascule.com')

# Configuration de sécurité pour l'authentification à deux facteurs
TWO_FACTOR_AUTH = {
    'CODE_EXPIRY_MINUTES': 15,  # Expiration du code de vérification
    'MAX_ATTEMPTS_PER_HOUR': 5,  # Nombre maximum de tentatives par heure
    'SUSPICIOUS_ACTIVITY_THRESHOLD': {
        'FAILED_LOGINS': 5,  # Nombre de tentatives échouées avant suspicion
        'DIFFERENT_IPS': 3,  # Nombre d'IPs différentes avant suspicion
    }
}
