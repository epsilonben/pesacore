"""
Commande Django pour nettoyer les anciennes notifications.
"""
from django.core.management.base import BaseCommand
from notifications.services import NotificationService

class Command(BaseCommand):
    help = 'Nettoie les anciennes notifications'

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=30,
            help='Nombre de jours à conserver (défaut: 30)'
        )

    def handle(self, *args, **options):
        """Exécute la commande."""
        try:
            days = options['days']
            self.stdout.write(f'Nettoyage des notifications de plus de {days} jours...')
            deleted_count = NotificationService.cleanup_old_notifications(days)
            self.stdout.write(
                self.style.SUCCESS(f'{deleted_count} notifications supprimées')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Erreur lors du nettoyage: {e}')
            )
