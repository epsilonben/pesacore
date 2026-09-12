#!/usr/bin/env python3
"""
Script de test avec backend console pour le développement
"""
import os
import sys
import django

# Ajouter le répertoire src au path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Configuration Django avec backend console
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.base')
django.setup()

from django.core.mail import send_mail
from django.conf import settings
from django.core.mail.backends.console import EmailBackend

def test_email_console():
    print("Test d'envoi d'email avec backend console...")
    print("=" * 50)
    
    try:
        # Utiliser le backend console pour les tests
        from django.core.mail import get_connection
        connection = get_connection('django.core.mail.backends.console.EmailBackend')
        
        # Test d'envoi
        result = send_mail(
            subject='Test Email - Pont Bascule',
            message='Test d\'envoi d\'email depuis le systeme Pont Bascule.',
            from_email='noreply@pontbascule.ci',
            recipient_list=['test@example.com'],
            fail_silently=False,
            connection=connection
        )
        
        print(f"Email envoye ! Resultat: {result}")
        print("L'email devrait s'afficher dans la console ci-dessus.")
        
    except Exception as e:
        print(f"Erreur: {e}")
        print(f"Type: {type(e).__name__}")

if __name__ == "__main__":
    test_email_console()
