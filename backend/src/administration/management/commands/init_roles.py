from django.core.management.base import BaseCommand

from accounts.models import Role
from core.authorization_catalog import HISTORICAL_ROLES, ROLE_DEFINITIONS, STANDARD_ROLES


class Command(BaseCommand):
    help = 'Initialise les rôles par défaut pour le système'

    def handle(self, *args, **options):
        created_count = 0
        preserved_count = 0
        catalog = {
            **{name: data['description'] for name, data in ROLE_DEFINITIONS.items()},
            **HISTORICAL_ROLES,
        }

        for name in list(STANDARD_ROLES) + list(HISTORICAL_ROLES):
            role = Role.objects.filter(name=name).first()
            if role is None:
                if name in HISTORICAL_ROLES and name not in STANDARD_ROLES:
                    continue
                Role.objects.create(
                    name=name,
                    description=catalog[name],
                    is_active=True,
                )
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'Rôle créé: {name}'))
            else:
                preserved_count += 1
                self.stdout.write(self.style.WARNING(f'Rôle conservé: {role.name}'))

        self.stdout.write(
            self.style.SUCCESS(
                f'Résumé: {created_count} rôles créés, {preserved_count} rôles conservés'
            )
        )
