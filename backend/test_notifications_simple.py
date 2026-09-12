#!/usr/bin/env python3
"""
Test du système de notifications étendu - Version simplifiée
"""
import os
import django
from django.utils import timezone
from datetime import timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.base')
django.setup()

from accounts.models import User
from sitesmgmt.models import Site, UserSiteAssignment, Tenant
from weighing.models import Pesee, Produit, Camion, StatutPesee
from pont_bascule.models import PontBascule
from notifications.models import RealTimeNotification, NotificationPreference, RealTimeNotificationType
from notifications.services import NotificationService
from django.db.models import Q

print("🔔 Test du système de notifications étendu - Version simplifiée...")
print("=" * 70)

try:
    # 1. Récupérer les données existantes
    print("1. Récupération des données existantes...")
    
    # Utilisateur principal (opérateur)
    user_operator = User.objects.get(username='epsilonben')
    print(f"   ✅ Opérateur: {user_operator.username}")
    
    # Site
    site = Site.objects.filter(is_active=True).first()
    print(f"   ✅ Site: {site.name}")
    
    # Produit et camion
    produit, _ = Produit.objects.get_or_create(nom='Amandes de cajou', defaults={'code': 'AC001', 'unite': 'kg', 'statut': 'actif'})
    camion, _ = Camion.objects.get_or_create(immatriculation='01AA256BD', defaults={'type_vehicule': 'CAMION'})
    
    # Pont bascule existant ou créer un nouveau
    pont_bascule = PontBascule.objects.filter(site=site).first()
    if not pont_bascule:
        pont_bascule = PontBascule.objects.create(
            name='Pont Bascule Principal', 
            site=site, 
            tenant=site.tenant,
            code='PB001'
        )
    print(f"   ✅ Pont bascule: {pont_bascule.name}")
    
    # 2. Vérifier les utilisateurs qui recevront les notifications
    print("\n2. Vérification des utilisateurs cibles...")
    
    # Utilisateurs assignés au site
    site_users = User.objects.filter(
        site_assignments__site=site,
        site_assignments__is_active=True,
        is_active=True
    ).distinct()
    
    print(f"   📊 Utilisateurs assignés au site '{site.name}': {site_users.count()}")
    for user in site_users:
        print(f"      - {user.username} ({user.get_full_name()})")
    
    # Administrateurs
    admin_users = User.objects.filter(
        is_superuser=True,
        is_active=True
    )
    
    print(f"   📊 Administrateurs: {admin_users.count()}")
    for user in admin_users:
        print(f"      - {user.username} ({user.get_full_name()})")
    
    # 3. Créer une pesée de test
    print("\n3. Création d'une pesée de test...")
    
    pesee = Pesee.objects.create(
        reference=f'TEST-EXT-{timezone.now().strftime("%H%M%S")}',
        site=site,
        produit=produit,
        camion=camion,
        agent=user_operator,
        pont_bascule=pont_bascule,
        statut=StatutPesee.EN_COURS,
        poids_brut=1000,
        poids_tare=200,
        poids_net=800
    )
    print(f"   ✅ Pesée créée: {pesee.reference}")
    
    # 4. Compter les notifications avant le test
    print("\n4. État des notifications avant le test...")
    
    total_notifications_before = RealTimeNotification.objects.count()
    print(f"   📊 Total notifications avant: {total_notifications_before}")
    
    # 5. Déclencher les notifications
    print("\n5. Déclenchement des notifications...")
    
    # Notification de démarrage
    print("   🔔 Notification de démarrage...")
    NotificationService.notify_weighing_started(pesee)
    
    # Notification de completion
    print("   🔔 Notification de completion...")
    pesee.statut = StatutPesee.COMPLETEE
    pesee.save(update_fields=['statut'])
    
    # Notification de refoulement
    print("   🔔 Notification de refoulement...")
    pesee.statut = StatutPesee.REFOULEE
    pesee.save(update_fields=['statut'])
    
    # 6. Vérifier les notifications après le test
    print("\n6. État des notifications après le test...")
    
    total_notifications_after = RealTimeNotification.objects.count()
    print(f"   📊 Total notifications après: {total_notifications_after}")
    print(f"   📊 Nouvelles notifications: {total_notifications_after - total_notifications_before}")
    
    # Vérifier par utilisateur
    print("\n   📋 Détail par utilisateur:")
    for user in site_users:
        count = RealTimeNotification.objects.filter(user=user).count()
        new_count = RealTimeNotification.objects.filter(
            user=user,
            created_at__gte=timezone.now() - timedelta(minutes=5)
        ).count()
        print(f"      - {user.username}: {count} total ({new_count} nouvelles)")
    
    for user in admin_users:
        count = RealTimeNotification.objects.filter(user=user).count()
        new_count = RealTimeNotification.objects.filter(
            user=user,
            created_at__gte=timezone.now() - timedelta(minutes=5)
        ).count()
        print(f"      - {user.username} (admin): {count} total ({new_count} nouvelles)")
    
    # 7. Afficher les dernières notifications
    print("\n7. Dernières notifications créées:")
    recent_notifications = RealTimeNotification.objects.filter(
        created_at__gte=timezone.now() - timedelta(minutes=5)
    ).order_by('-created_at')[:10]
    
    for notif in recent_notifications:
        print(f"   🔔 {notif.user.username}: {notif.title} - {notif.message}")
    
    print("\n" + "=" * 70)
    print("✅ Test terminé avec succès!")
    print(f"📊 Résumé: {total_notifications_after - total_notifications_before} nouvelles notifications créées")
    print(f"👥 Utilisateurs notifiés: {site_users.count()} utilisateurs du site + {admin_users.count()} administrateurs")

except User.DoesNotExist:
    print("❌ Erreur: L'utilisateur 'epsilonben' n'existe pas. Veuillez le créer ou ajuster le script.")
except Exception as e:
    print(f"❌ Une erreur est survenue: {e}")
    import traceback
    traceback.print_exc()