"""Initialise les permissions et rôles via le catalogue système."""
from django.core.management.base import BaseCommand, CommandError

from core.production_bootstrap import ProductionBootstrap


class Command(BaseCommand):
    help = 'Initialise les permissions et rôles du système'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Option historique désactivée: aucune suppression automatique',
        )

    def handle(self, *args, **options):
        if options['reset']:
            raise CommandError(
                '--reset est désactivé: les rôles et permissions existants ne sont pas supprimés.'
            )
        report = ProductionBootstrap().run()
        self.stdout.write(report.as_text())
        if report.blocking:
            raise CommandError('Initialisation des permissions incomplète')
        self.stdout.write(self.style.SUCCESS('Permissions et rôles initialisés avec succès!'))
