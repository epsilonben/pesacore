"""
Services pour le système de notifications.
"""
from django.contrib.auth import get_user_model
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta
from .models import RealTimeNotification, NotificationTemplate, NotificationPreference, RealTimeNotificationType
import logging

logger = logging.getLogger(__name__)
User = get_user_model()

class NotificationService:
    """Service pour gérer les notifications."""
    
    @staticmethod
    def create_notification(
        user_id: int,
        notification_type: str,
        title: str,
        message: str,
        data: dict = None,
        use_template: bool = True
    ) -> RealTimeNotification:
        """Crée une notification pour un utilisateur."""
        try:
            user = User.objects.get(id=user_id)
            
            # Vérifier les préférences de l'utilisateur
            preferences, _ = NotificationPreference.objects.get_or_create(user=user)
            if not preferences.is_enabled_for_type(notification_type):
                logger.info(f"Notifications désactivées pour {notification_type} pour l'utilisateur {user.username}")
                return None
            
            # Utiliser un template si demandé
            if use_template:
                try:
                    template = NotificationTemplate.objects.get(type=notification_type, is_active=True)
                    rendered = template.render(data or {})
                    title = rendered['title']
                    message = rendered['message']
                except NotificationTemplate.DoesNotExist:
                    logger.warning(f"Template non trouvé pour le type {notification_type}")
            
            # Créer la notification
            notification = RealTimeNotification.objects.create(
                user=user,
                type=notification_type,
                title=title,
                message=message,
                data=data or {}
            )
            
            logger.info(f"Notification créée: {notification.title} pour {user.username}")
            return notification
            
        except User.DoesNotExist:
            logger.error(f"Utilisateur {user_id} non trouvé")
            return None
        except Exception as e:
            logger.error(f"Erreur lors de la création de la notification: {e}")
            return None
    
    @staticmethod
    def notify_weighing_started(weighing):
        """Notifie le démarrage d'une pesée."""
        try:
            # Notifier l'opérateur
            if weighing.agent:
                NotificationService.create_notification(
                    user_id=weighing.agent.id,
                    notification_type=RealTimeNotificationType.WEIGHING_STARTED,
                    title="Pesée démarrée",
                    message=f"La pesée {weighing.reference} a été démarrée",
                    data={
                        'weighing_id': weighing.id,
                        'weighing_reference': weighing.reference,
                        'product_name': weighing.produit.nom if weighing.produit else 'Produit non spécifié',
                        'vehicle_plate': weighing.camion.immatriculation if weighing.camion else 'Véhicule non spécifié'
                    }
                )
            
            # Notifier tous les utilisateurs du même site + les administrateurs
            if weighing.site:
                # Récupérer tous les utilisateurs assignés au site
                site_users = User.objects.filter(
                    site_assignments__site=weighing.site,
                    site_assignments__is_active=True,
                    is_active=True
                ).distinct()
                
                # Récupérer tous les superutilisateurs (administrateurs)
                admin_users = User.objects.filter(
                    is_superuser=True,
                    is_active=True
                )
                
                # Combiner les deux groupes et exclure l'opérateur de la pesée
                all_users = list(site_users) + list(admin_users)
                
                # Supprimer les doublons et l'opérateur
                unique_users = []
                seen_ids = set()
                operator_id = weighing.agent.id if weighing.agent else None
                
                for user in all_users:
                    if user.id not in seen_ids and user.id != operator_id:
                        unique_users.append(user)
                        seen_ids.add(user.id)
                
                for user in unique_users:
                    NotificationService.create_notification(
                        user_id=user.id,
                        notification_type=RealTimeNotificationType.WEIGHING_STARTED,
                        title="Nouvelle pesée démarrée",
                        message=f"Une nouvelle pesée {weighing.reference} a été démarrée sur le site {weighing.site.name}",
                        data={
                            'weighing_id': weighing.id,
                            'weighing_reference': weighing.reference,
                            'site_name': weighing.site.name,
                            'operator_name': weighing.agent.get_full_name() if weighing.agent else 'Opérateur non spécifié'
                        }
                    )
                    
        except Exception as e:
            logger.error(f"Erreur lors de la notification de démarrage de pesée: {e}")
    
    @staticmethod
    def notify_weighing_completed(weighing):
        """Notifie la completion d'une pesée."""
        try:
            # Notifier l'opérateur
            if weighing.agent:
                NotificationService.create_notification(
                    user_id=weighing.agent.id,
                    notification_type=RealTimeNotificationType.WEIGHING_COMPLETED,
                    title="Pesée terminée",
                    message=f"La pesée {weighing.reference} a été terminée avec succès",
                    data={
                        'weighing_id': weighing.id,
                        'weighing_reference': weighing.reference,
                        'net_weight': float(weighing.poids_net) if weighing.poids_net else 0,
                        'product_name': weighing.produit.nom if weighing.produit else 'Produit non spécifié'
                    }
                )
            
            # Notifier tous les utilisateurs du même site + les administrateurs
            if weighing.site:
                # Récupérer tous les utilisateurs assignés au site
                site_users = User.objects.filter(
                    site_assignments__site=weighing.site,
                    site_assignments__is_active=True,
                    is_active=True
                ).distinct()
                
                # Récupérer tous les superutilisateurs (administrateurs)
                admin_users = User.objects.filter(
                    is_superuser=True,
                    is_active=True
                )
                
                # Combiner les deux groupes et exclure l'opérateur de la pesée
                all_users = list(site_users) + list(admin_users)
                
                # Supprimer les doublons et l'opérateur
                unique_users = []
                seen_ids = set()
                operator_id = weighing.agent.id if weighing.agent else None
                
                for user in all_users:
                    if user.id not in seen_ids and user.id != operator_id:
                        unique_users.append(user)
                        seen_ids.add(user.id)
                
                for user in unique_users:
                    NotificationService.create_notification(
                        user_id=user.id,
                        notification_type=RealTimeNotificationType.WEIGHING_COMPLETED,
                        title="Pesée terminée",
                        message=f"La pesée {weighing.reference} a été terminée sur le site {weighing.site.name}",
                        data={
                            'weighing_id': weighing.id,
                            'weighing_reference': weighing.reference,
                            'site_name': weighing.site.name,
                            'net_weight': float(weighing.poids_net) if weighing.poids_net else 0
                        }
                    )
                    
        except Exception as e:
            logger.error(f"Erreur lors de la notification de completion de pesée: {e}")
    
    @staticmethod
    def notify_weighing_rejected(weighing, reason: str = None):
        """Notifie le refoulement d'une pesée."""
        try:
            # Notifier l'opérateur
            if weighing.agent:
                NotificationService.create_notification(
                    user_id=weighing.agent.id,
                    notification_type=RealTimeNotificationType.WEIGHING_REJECTED,
                    title="Pesée refoulée",
                    message=f"La pesée {weighing.reference} a été refoulée{f' - {reason}' if reason else ''}",
                    data={
                        'weighing_id': weighing.id,
                        'weighing_reference': weighing.reference,
                        'rejection_reason': reason or 'Raison non spécifiée',
                        'product_name': weighing.produit.nom if weighing.produit else 'Produit non spécifié'
                    }
                )
            
            # Notifier tous les utilisateurs du même site + les administrateurs
            if weighing.site:
                # Récupérer tous les utilisateurs assignés au site
                site_users = User.objects.filter(
                    site_assignments__site=weighing.site,
                    site_assignments__is_active=True,
                    is_active=True
                ).distinct()
                
                # Récupérer tous les superutilisateurs (administrateurs)
                admin_users = User.objects.filter(
                    is_superuser=True,
                    is_active=True
                )
                
                # Combiner les deux groupes et exclure l'opérateur de la pesée
                all_users = list(site_users) + list(admin_users)
                
                # Supprimer les doublons et l'opérateur
                unique_users = []
                seen_ids = set()
                operator_id = weighing.agent.id if weighing.agent else None
                
                for user in all_users:
                    if user.id not in seen_ids and user.id != operator_id:
                        unique_users.append(user)
                        seen_ids.add(user.id)
                
                for user in unique_users:
                    NotificationService.create_notification(
                        user_id=user.id,
                        notification_type=RealTimeNotificationType.WEIGHING_REJECTED,
                        title="Pesée refoulée",
                        message=f"La pesée {weighing.reference} a été refoulée sur le site {weighing.site.name}",
                        data={
                            'weighing_id': weighing.id,
                            'weighing_reference': weighing.reference,
                            'site_name': weighing.site.name,
                            'rejection_reason': reason or 'Raison non spécifiée'
                        }
                    )
                    
        except Exception as e:
            logger.error(f"Erreur lors de la notification de refoulement de pesée: {e}")
    
    @staticmethod
    def create_weekly_summary():
        """Crée un résumé hebdomadaire pour tous les utilisateurs actifs."""
        try:
            # Calculer la période (semaine précédente)
            end_date = timezone.now().date()
            start_date = end_date - timedelta(days=7)
            
            # Récupérer les statistiques de la semaine
            from weighing.models import Pesee
            weekly_stats = Pesee.objects.filter(
                date_heure__date__gte=start_date,
                date_heure__date__lte=end_date
            ).aggregate(
                total_pesees=models.Count('id'),
                completed_pesees=models.Count('id', filter=models.Q(statut='COMPLETEE')),
                rejected_pesees=models.Count('id', filter=models.Q(statut='REFOULEE')),
                total_weight=models.Sum('poids_net')
            )
            
            # Notifier tous les utilisateurs actifs
            active_users = User.objects.filter(is_active=True)
            
            for user in active_users:
                NotificationService.create_notification(
                    user_id=user.id,
                    notification_type=RealTimeNotificationType.WEEKLY_SUMMARY,
                    title="Résumé hebdomadaire",
                    message=f"Résumé de la semaine du {start_date.strftime('%d/%m/%Y')} au {end_date.strftime('%d/%m/%Y')}",
                    data={
                        'start_date': start_date.isoformat(),
                        'end_date': end_date.isoformat(),
                        'total_pesees': weekly_stats['total_pesees'] or 0,
                        'completed_pesees': weekly_stats['completed_pesees'] or 0,
                        'rejected_pesees': weekly_stats['rejected_pesees'] or 0,
                        'total_weight': float(weekly_stats['total_weight'] or 0)
                    }
                )
                
            logger.info(f"Résumé hebdomadaire créé pour {active_users.count()} utilisateurs")
            
        except Exception as e:
            logger.error(f"Erreur lors de la création du résumé hebdomadaire: {e}")
    
    @staticmethod
    def cleanup_old_notifications(days: int = 30):
        """Supprime les anciennes notifications."""
        try:
            cutoff_date = timezone.now() - timedelta(days=days)
            deleted_count, _ = RealTimeNotification.objects.filter(
                created_at__lt=cutoff_date,
                read=True
            ).delete()
            
            logger.info(f"Supprimé {deleted_count} anciennes notifications")
            return deleted_count
            
        except Exception as e:
            logger.error(f"Erreur lors du nettoyage des anciennes notifications: {e}")
            return 0
