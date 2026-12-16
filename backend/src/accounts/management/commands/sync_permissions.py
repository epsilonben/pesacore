"""Synchronise les permissions applicatives sans écraser les personnalisations."""
from django.core.management.base import BaseCommand, CommandError

from core.production_bootstrap import ProductionBootstrap


class Command(BaseCommand):
    help = 'Crée les permissions standard manquantes de la plateforme'

    def handle(self, *args, **options):
        report = ProductionBootstrap(permissions_only=True).run()
        self.stdout.write(report.as_text())
        if report.blocking:
            raise CommandError('Synchronisation des permissions incomplète')
