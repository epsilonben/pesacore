"""
Commande Django pour envoyer le résumé hebdomadaire.
"""
from django.core.management.base import BaseCommand
from notifications.services import NotificationService

class Command(BaseCommand):
    help = 'Envoie le résumé hebdomadaire des pesées à tous les utilisateurs'

    def handle(self, *args, **options):
        """Exécute la commande."""
        try:
            self.stdout.write('Envoi du résumé hebdomadaire...')
            NotificationService.create_weekly_summary()
            self.stdout.write(
                self.style.SUCCESS('Résumé hebdomadaire envoyé avec succès')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Erreur lors de l\'envoi du résumé: {e}')
            )
