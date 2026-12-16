from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from core.production_bootstrap import assign_platform_admin


User = get_user_model()


class Command(BaseCommand):
    help = 'Affecte explicitement PLATFORM_SUPER_ADMIN ou PLATFORM_ADMIN à un compte autorisé'

    def add_arguments(self, parser):
        parser.add_argument('--username', required=True, help='Compte cible, jamais sélectionné automatiquement')
        parser.add_argument(
            '--actor',
            help='Compte responsable de l’affectation, pour la traçabilité',
        )
        parser.add_argument('--dry-run', action='store_true')

    def handle(self, *args, **options):
        actor = None
        if options.get('actor'):
            actor = User.objects.filter(username=options['actor']).first()
            if actor is None:
                raise CommandError(f'Compte actor introuvable: {options["actor"]}')
            if not (actor.is_superuser or actor.is_staff):
                raise CommandError('Le compte actor doit être staff ou superuser')

        report = assign_platform_admin(
            options['username'],
            actor=actor,
            dry_run=options['dry_run'],
        )
        self.stdout.write(report.as_text())
        if report.blocking:
            raise CommandError('Affectation plateforme refusée')
