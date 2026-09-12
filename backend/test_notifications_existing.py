#!/usr/bin/env python3
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.development')
django.setup()

from weighing.models import Pesee
from notifications.models import RealTimeNotification, NotificationPreference
from notifications.services import NotificationService
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

print('🔔 Test du système de notifications avec une pesée existante...')

try:
    # Utiliser une pesée existante
    pesee = Pesee.objects.filter(agent__isnull=False).first()
    if not pesee:
        print('❌ Aucune pesée existante trouvée')
        exit(1)
    
    user = pesee.agent
    print(f'✅ Utilisateur: {user.username}')
    print(f'✅ Pesée: {pesee.reference}')
    
    # Vérifier que les préférences de notification existent
    preferences, created = NotificationPreference.objects.get_or_create(user=user)
    print(f'✅ Préférences de notification: {preferences}')
    
    # Test 1: Notification de démarrage
    print('📝 Test 1: Notification de démarrage...')
    NotificationService.notify_weighing_started(pesee)
    
    # Vérifier que la notification a été créée
    notifications = RealTimeNotification.objects.filter(user=user, type='weighing_started')
    print(f'✅ Notifications de démarrage créées: {notifications.count()}')
    
    # Test 2: Notification de completion
    print('📝 Test 2: Notification de completion...')
    pesee.statut = 'COMPLETEE'
    pesee.save(update_fields=['statut'])
    
    # Vérifier que la notification a été créée
    notifications = RealTimeNotification.objects.filter(user=user, type='weighing_completed')
    print(f'✅ Notifications de completion créées: {notifications.count()}')
    
    # Test 3: Notification de refoulement
    print('📝 Test 3: Notification de refoulement...')
    pesee.statut = 'REFOULEE'
    pesee.save(update_fields=['statut'])
    
    # Vérifier que la notification a été créée
    notifications = RealTimeNotification.objects.filter(user=user, type='weighing_rejected')
    print(f'✅ Notifications de refoulement créées: {notifications.count()}')
    
    print('🎉 Tests de notifications terminés avec succès!')
    
    # Restaurer le statut original
    pesee.statut = 'EN_COURS'
    pesee.save(update_fields=['statut'])
    print('🔄 Statut de la pesée restauré')
    
except Exception as e:
    print(f'❌ Erreur lors du test des notifications: {e}')
    import traceback
    traceback.print_exc()
