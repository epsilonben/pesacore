#!/usr/bin/env python3
"""
Test du système de notifications étendu - Envoi à tous les utilisateurs du site + administrateurs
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

print("🔔 Test du système de notifications étendu...")
print("=" * 60)

try:
    # 1. Récupérer ou créer les données de test
    print("1. Préparation des données de test...")
    
    # Utilisateur principal (opérateur)
    user_operator = User.objects.get(username='epsilonben')
    print(f"   ✅ Opérateur: {user_operator.username}")
    
    # Site
    site = Site.objects.filter(is_active=True).first()
    if not site:
        tenant = Tenant.objects.first()
        if not tenant:
            tenant = Tenant.objects.create(name='Test Tenant', code='TEST', is_active=True)
        site = Site.objects.create(name='Site Test', tenant=tenant, address='Adresse Test', contact_email='test@site.com', contact_phone='0123456789', is_active=True)
    print(f"   ✅ Site: {site.name}")
    
    # Produit et camion
    produit, _ = Produit.objects.get_or_create(nom='Amandes de cajou', defaults={'code': 'AC001', 'unite': 'kg', 'statut': 'actif'})
    camion, _ = Camion.objects.get_or_create(immatriculation='01AA256BD', defaults={'type_vehicule': 'CAMION'})
    pont_bascule, _ = PontBascule.objects.get_or_create(
        name='Pont Bascule Principal', 
        defaults={
            'site': site, 
            'tenant': site.tenant,
            'code': 'PB001'
        }
    )
    
    # 2. Créer des utilisateurs de test assignés au site
    print("\n2. Création d'utilisateurs de test assignés au site...")
    
    # Créer des utilisateurs de test
    test_users = []
    for i in range(3):
        username = f'test_user_site_{i+1}'
        email = f'test{i+1}@site.com'
        
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'email': email,
                'first_name': f'Test{i+1}',
                'last_name': 'User',
                'is_active': True
            }
        )
        
        if created:
            print(f"   ✅ Utilisateur créé: {user.username}")
        else:
            print(f"   ✅ Utilisateur existant: {user.username}")
        
        test_users.append(user)
        
        # Assigner l'utilisateur au site
        assignment, created = UserSiteAssignment.objects.get_or_create(
            user=user,
            site=site,
            defaults={
                'role_id': 1,  # Rôle par défaut
                'is_active': True,
                'session_type': 'PERMANENTE'
            }
        )
        
        if created:
            print(f"   ✅ Assignment créé: {user.username} -> {site.name}")
        else:
            print(f"   ✅ Assignment existant: {user.username} -> {site.name}")
    
    # 3. Créer un administrateur de test
    print("\n3. Création d'un administrateur de test...")
    admin_user, created = User.objects.get_or_create(
        username='test_admin',
        defaults={
            'email': 'admin@test.com',
            'first_name': 'Test',
            'last_name': 'Admin',
            'is_active': True,
            'is_superuser': True,
            'is_staff': True
        }
    )
    
    if created:
        print(f"   ✅ Administrateur créé: {admin_user.username}")
    else:
        print(f"   ✅ Administrateur existant: {admin_user.username}")
    
    # 4. Vérifier les utilisateurs qui recevront les notifications
    print("\n4. Vérification des utilisateurs cibles...")
    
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
    
    # 5. Créer une pesée de test
    print("\n5. Création d'une pesée de test...")
    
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
    
    # 6. Compter les notifications avant le test
    print("\n6. État des notifications avant le test...")
    
    total_notifications_before = RealTimeNotification.objects.count()
    print(f"   📊 Total notifications avant: {total_notifications_before}")
    
    for user in site_users:
        count = RealTimeNotification.objects.filter(user=user).count()
        print(f"      - {user.username}: {count} notifications")
    
    for user in admin_users:
        count = RealTimeNotification.objects.filter(user=user).count()
        print(f"      - {user.username} (admin): {count} notifications")
    
    # 7. Déclencher les notifications
    print("\n7. Déclenchement des notifications...")
    
    # Notification de démarrage (déjà créée lors de la création)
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
    
    # 8. Vérifier les notifications après le test
    print("\n8. État des notifications après le test...")
    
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
    
    # 9. Afficher les dernières notifications
    print("\n9. Dernières notifications créées:")
    recent_notifications = RealTimeNotification.objects.filter(
        created_at__gte=timezone.now() - timedelta(minutes=5)
    ).order_by('-created_at')[:10]
    
    for notif in recent_notifications:
        print(f"   🔔 {notif.user.username}: {notif.title} - {notif.message}")
    
    print("\n" + "=" * 60)
    print("✅ Test terminé avec succès!")
    print(f"📊 Résumé: {total_notifications_after - total_notifications_before} nouvelles notifications créées")
    print(f"👥 Utilisateurs notifiés: {site_users.count()} utilisateurs du site + {admin_users.count()} administrateurs")

except User.DoesNotExist:
    print("❌ Erreur: L'utilisateur 'epsilonben' n'existe pas. Veuillez le créer ou ajuster le script.")
except Exception as e:
    print(f"❌ Une erreur est survenue: {e}")
    import traceback
    traceback.print_exc()
