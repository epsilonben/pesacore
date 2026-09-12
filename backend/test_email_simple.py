#!/usr/bin/env python3
"""
Script de test simple pour vérifier l'envoi d'emails
"""
import os
import sys
import django

# Ajouter le répertoire src au path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.base')
django.setup()

from django.core.mail import send_mail
from django.conf import settings

def test_email():
    print("Test d'envoi d'email...")
    print("=" * 50)
    
    # Afficher la configuration
    print(f"EMAIL_BACKEND: {settings.EMAIL_BACKEND}")
    print(f"EMAIL_HOST: {settings.EMAIL_HOST}")
    print(f"EMAIL_PORT: {settings.EMAIL_PORT}")
    print(f"EMAIL_USE_TLS: {settings.EMAIL_USE_TLS}")
    print(f"EMAIL_HOST_USER: {settings.EMAIL_HOST_USER}")
    print(f"DEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}")
    print()
    
    try:
        # Test d'envoi
        result = send_mail(
            subject='Test Email - Pont Bascule',
            message='Test d\'envoi d\'email depuis le systeme Pont Bascule.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=['test@example.com'],
            fail_silently=False
        )
        
        print(f"Email envoye ! Resultat: {result}")
        
    except Exception as e:
        print(f"Erreur: {e}")
        print(f"Type: {type(e).__name__}")

if __name__ == "__main__":
    test_email()