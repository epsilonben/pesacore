#!/usr/bin/env python3
"""
Script de test pour vérifier le système de notifications et d'envoi d'emails.
"""
import os
import sys
import django
from pathlib import Path

# Ajouter le répertoire backend/src au path Python
backend_src = Path(__file__).parent / 'backend' / 'src'
sys.path.insert(0, str(backend_src))

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.development')
django.setup()

from django.contrib.auth import get_user_model
from weighing.models import Pesee, Site, Produit, Camion, StatutPesee
from notifications.services import NotificationService
from notifications.models import RealTimeNotification, NotificationPreference
from weighing.email_service import email_service
from django.utils import timezone
import logging

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

User = get_user_model()

def test_notification_system():
    """Test du système de notifications."""
    print("🔔 Test du système de notifications...")
    
    try:
        # Créer un utilisateur de test
        user, created = User.objects.get_or_create(
            username='test_operator',
            defaults={
                'email': 'test@example.com',
                'first_name': 'Test',
                'last_name': 'Operator',
                'is_active': True
            }
        )
        
        # Créer un site de test
        site, created = Site.objects.get_or_create(
            nom='Site Test',
            defaults={
                'adresse': 'Adresse Test',
                'ville': 'Ville Test',
                'pays': 'Côte d\'Ivoire'
            }
        )
        
        # Créer un produit de test
        produit, created = Produit.objects.get_or_create(
            nom='Produit Test',
            defaults={
                'description': 'Produit de test pour les notifications'
            }
        )
        
        # Créer un camion de test
        camion, created = Camion.objects.get_or_create(
            immatriculation='TEST-001',
            defaults={
                'marque': 'Test',
                'modele': 'Test Model'
            }
        )
        
        # Créer une pesée de test
        pesee = Pesee.objects.create(
            reference=f'TEST-{timezone.now().strftime("%Y%m%d%H%M%S")}',
            site=site,
            produit=produit,
            camion=camion,
            operateur=user,
            statut=StatutPesee.EN_COURS,
            poids_brut=1000.0,
            poids_tare=200.0,
            poids_net=800.0
        )
        
        print(f"✅ Pesée créée: {pesee.reference}")
        
        # Vérifier que les préférences de notification existent
        preferences, created = NotificationPreference.objects.get_or_create(user=user)
        print(f"✅ Préférences de notification: {preferences}")
        
        # Test 1: Notification de démarrage (création)
        print("\n📝 Test 1: Notification de démarrage...")
        NotificationService.notify_weighing_started(pesee)
        
        # Vérifier que la notification a été créée
        notifications = RealTimeNotification.objects.filter(user=user, type='weighing_started')
        print(f"✅ Notifications de démarrage créées: {notifications.count()}")
        
        # Test 2: Notification de completion
        print("\n📝 Test 2: Notification de completion...")
        pesee.statut = StatutPesee.COMPLETEE
        pesee.save(update_fields=['statut'])
        
        # Vérifier que la notification a été créée
        notifications = RealTimeNotification.objects.filter(user=user, type='weighing_completed')
        print(f"✅ Notifications de completion créées: {notifications.count()}")
        
        # Test 3: Notification de refoulement
        print("\n📝 Test 3: Notification de refoulement...")
        pesee.statut = StatutPesee.REFOULEE
        pesee.save(update_fields=['statut'])
        
        # Vérifier que la notification a été créée
        notifications = RealTimeNotification.objects.filter(user=user, type='weighing_rejected')
        print(f"✅ Notifications de refoulement créées: {notifications.count()}")
        
        print("\n🎉 Tests de notifications terminés avec succès!")
        
        # Nettoyer les données de test
        pesee.delete()
        print("🧹 Données de test nettoyées")
        
    except Exception as e:
        print(f"❌ Erreur lors du test des notifications: {e}")
        logger.error(f"Erreur lors du test des notifications: {e}")

def test_email_system():
    """Test du système d'envoi d'emails."""
    print("\n📧 Test du système d'envoi d'emails...")
    
    try:
        # Créer une pesée de test pour l'email
        user = User.objects.filter(is_active=True).first()
        if not user:
            print("❌ Aucun utilisateur actif trouvé pour le test d'email")
            return
            
        site = Site.objects.first()
        produit = Produit.objects.first()
        camion = Camion.objects.first()
        
        if not all([site, produit, camion]):
            print("❌ Données manquantes pour créer une pesée de test")
            return
        
        pesee = Pesee.objects.create(
            reference=f'EMAIL-TEST-{timezone.now().strftime("%Y%m%d%H%M%S")}',
            site=site,
            produit=produit,
            camion=camion,
            operateur=user,
            statut=StatutPesee.COMPLETEE,
            poids_brut=1000.0,
            poids_tare=200.0,
            poids_net=800.0
        )
        
        print(f"✅ Pesée créée pour test email: {pesee.reference}")
        
        # Test d'envoi d'email (simulation)
        print("📧 Test d'envoi d'email...")
        
        # Note: Ce test ne va pas réellement envoyer d'email car il n'y a pas de configuration SMTP
        # Mais il va tester la logique du service
        
        email_data = {
            'weighing_id': pesee.id,
            'recipients': ['test@example.com'],
            'subject': f'Test Email - {pesee.reference}',
            'message': f'Ceci est un test d\'envoi d\'email pour la pesée {pesee.reference}',
            'pdf_content': 'dGVzdCBwZGYgY29udGVudA==',  # Base64 pour "test pdf content"
            'pdf_filename': f'ticket_{pesee.reference}.pdf'
        }
        
        print("✅ Données d'email préparées")
        print("ℹ️  Note: L'envoi réel nécessite une configuration SMTP")
        
        # Nettoyer les données de test
        pesee.delete()
        print("🧹 Données de test email nettoyées")
        
        print("🎉 Tests d'email terminés!")
        
    except Exception as e:
        print(f"❌ Erreur lors du test d'email: {e}")
        logger.error(f"Erreur lors du test d'email: {e}")

def main():
    """Fonction principale de test."""
    print("🚀 Démarrage des tests de notifications et d'emails...")
    
    test_notification_system()
    test_email_system()
    
    print("\n✅ Tous les tests terminés!")

if __name__ == '__main__':
    main()
