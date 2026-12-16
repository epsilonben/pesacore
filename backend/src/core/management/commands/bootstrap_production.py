from django.core.management.base import BaseCommand, CommandError

from core.production_bootstrap import ProductionBootstrap


class Command(BaseCommand):
    help = 'Initialise de façon idempotente les permissions, rôles et référentiels de production'

    def add_arguments(self, parser):
        parser.add_argument('--dry-run', action='store_true', help='Simule sans écriture persistante')
        parser.add_argument('--permissions-only', action='store_true')
        parser.add_argument('--roles-only', action='store_true')
        parser.add_argument('--references-only', action='store_true')
        parser.add_argument('--check', action='store_true', help='Vérifie l’état sans créer')

    def handle(self, *args, **options):
        exclusive = [
            options['permissions_only'],
            options['roles_only'],
            options['references_only'],
        ]
        if sum(bool(flag) for flag in exclusive) > 1:
            raise CommandError(
                'Utiliser une seule option parmi --permissions-only, --roles-only et --references-only'
            )

        bootstrap = ProductionBootstrap(
            dry_run=options['dry_run'] or options['check'],
            permissions_only=options['permissions_only'],
            roles_only=options['roles_only'],
            references_only=options['references_only'],
        )
        report = bootstrap.run(check_only=options['check'])
        self.stdout.write(report.as_text())
        if report.blocking or (options['check'] and report.missing):
            raise CommandError('Initialisation incomplète ou incohérente')
