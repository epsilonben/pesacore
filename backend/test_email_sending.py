#!/usr/bin/env python3
"""
Script de test pour vérifier l'envoi d'emails depuis le backend Django
"""
import os
import django
from django.core.mail import send_mail
from django.conf import settings

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.base')
django.setup()

def test_email_sending():
    """Test l'envoi d'un email simple."""
    print("📧 Test d'envoi d'email...")
    print("=" * 50)
    
    try:
        # Vérifier la configuration email
        print(f"📋 Configuration email:")
        print(f"   - EMAIL_BACKEND: {settings.EMAIL_BACKEND}")
        print(f"   - EMAIL_HOST: {settings.EMAIL_HOST}")
        print(f"   - EMAIL_PORT: {settings.EMAIL_PORT}")
        print(f"   - EMAIL_USE_TLS: {settings.EMAIL_USE_TLS}")
        print(f"   - EMAIL_HOST_USER: {settings.EMAIL_HOST_USER}")
        print(f"   - DEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}")
        print()
        
        # Test d'envoi d'email simple
        print("📤 Envoi d'un email de test...")
        
        result = send_mail(
            subject='Test Email - Pont Bascule',
            message='Ceci est un email de test pour vérifier la configuration email du système Pont Bascule.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=['test@example.com'],  # Email de test
            fail_silently=False
        )
        
        if result:
            print("✅ Email envoyé avec succès !")
            print(f"   - Nombre d'emails envoyés: {result}")
        else:
            print("❌ Échec de l'envoi de l'email")
            
    except Exception as e:
        print(f"❌ Erreur lors du test d'envoi d'email: {e}")
        print(f"   Type d'erreur: {type(e).__name__}")
        
        # Suggestions de résolution
        print("\n🔧 Suggestions de résolution:")
        print("   1. Vérifiez les variables d'environnement:")
        print("      - EMAIL_HOST")
        print("      - EMAIL_PORT") 
        print("      - EMAIL_HOST_USER")
        print("      - EMAIL_HOST_PASSWORD")
        print("      - DEFAULT_FROM_EMAIL")
        print("   2. Vérifiez la configuration du serveur SMTP")
        print("   3. Vérifiez les credentials email")

if __name__ == "__main__":
    test_email_sending()
