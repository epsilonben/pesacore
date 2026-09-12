"""
Signaux pour déclencher les notifications automatiquement.
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from weighing.models import Pesee
from .services import NotificationService
import logging

logger = logging.getLogger(__name__)

@receiver(post_save, sender=Pesee)
def notify_weighing_status_change(sender, instance, created, **kwargs):
    """Déclenche les notifications lors des changements de statut de pesée."""
    try:
        # Si c'est une nouvelle pesée (première sauvegarde)
        if created:
            logger.info(f"Nouvelle pesée créée: {instance.reference}")
            NotificationService.notify_weighing_started(instance)
            return
        
        # Vérifier les changements de statut
        update_fields = kwargs.get('update_fields', [])
        if update_fields and 'statut' in update_fields:
            if instance.statut == 'COMPLETEE':
                logger.info(f"Pesée terminée: {instance.reference}")
                NotificationService.notify_weighing_completed(instance)
            elif instance.statut == 'REFOULEE':
                logger.info(f"Pesée refoulée: {instance.reference}")
                NotificationService.notify_weighing_rejected(instance)
        # Si pas d'update_fields spécifiés, vérifier le changement de statut en comparant avec l'ancienne valeur
        elif not update_fields:
            # Récupérer l'ancienne valeur du statut depuis la base de données
            try:
                old_instance = Pesee.objects.get(pk=instance.pk)
                if hasattr(old_instance, '_state') and old_instance._state.db:
                    # Si l'instance existe déjà, récupérer l'ancien statut
                    old_statut = old_instance.statut
                    if old_statut != instance.statut:
                        if instance.statut == 'COMPLETEE':
                            logger.info(f"Pesée terminée: {instance.reference}")
                            NotificationService.notify_weighing_completed(instance)
                        elif instance.statut == 'REFOULEE':
                            logger.info(f"Pesée refoulée: {instance.reference}")
                            NotificationService.notify_weighing_rejected(instance)
            except Pesee.DoesNotExist:
                pass
                
    except Exception as e:
        logger.error(f"Erreur dans le signal de notification de pesée: {e}")
