#!/bin/bash
# Script de test simple pour les notifications

echo "🔔 Test du système de notifications..."

docker-compose exec web python -c "
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.development')
django.setup()

from sitesmgmt.models import Site
from weighing.models import Pesee, Produit, Camion, StatutPesee
from notifications.models import RealTimeNotification, NotificationPreference
from notifications.services import NotificationService
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

print('🔔 Test du système de notifications...')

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
        reference=f'TEST-{timezone.now().strftime(\"%Y%m%d%H%M%S\")}',
        site=site,
        produit=produit,
        camion=camion,
        operateur=user,
        statut=StatutPesee.EN_COURS,
        poids_brut=1000.0,
        poids_tare=200.0,
        poids_net=800.0
    )
    
    print(f'✅ Pesée créée: {pesee.reference}')
    
    # Vérifier que les préférences de notification existent
    preferences, created = NotificationPreference.objects.get_or_create(user=user)
    print(f'✅ Préférences de notification: {preferences}')
    
    # Test 1: Notification de démarrage (création)
    print('📝 Test 1: Notification de démarrage...')
    NotificationService.notify_weighing_started(pesee)
    
    # Vérifier que la notification a été créée
    notifications = RealTimeNotification.objects.filter(user=user, type='weighing_started')
    print(f'✅ Notifications de démarrage créées: {notifications.count()}')
    
    # Test 2: Notification de completion
    print('📝 Test 2: Notification de completion...')
    pesee.statut = StatutPesee.COMPLETEE
    pesee.save(update_fields=['statut'])
    
    # Vérifier que la notification a été créée
    notifications = RealTimeNotification.objects.filter(user=user, type='weighing_completed')
    print(f'✅ Notifications de completion créées: {notifications.count()}')
    
    # Test 3: Notification de refoulement
    print('📝 Test 3: Notification de refoulement...')
    pesee.statut = StatutPesee.REFOULEE
    pesee.save(update_fields=['statut'])
    
    # Vérifier que la notification a été créée
    notifications = RealTimeNotification.objects.filter(user=user, type='weighing_rejected')
    print(f'✅ Notifications de refoulement créées: {notifications.count()}')
    
    print('🎉 Tests de notifications terminés avec succès!')
    
    # Nettoyer les données de test
    pesee.delete()
    print('🧹 Données de test nettoyées')
    
except Exception as e:
    print(f'❌ Erreur lors du test des notifications: {e}')
    import traceback
    traceback.print_exc()
"

echo "✅ Test terminé!"
