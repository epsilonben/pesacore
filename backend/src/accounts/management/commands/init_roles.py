"""Initialise les rôles historiques et standards sans écraser l'existant."""
from django.core.management.base import BaseCommand

from core.authorization_catalog import HISTORICAL_ROLES, ROLE_DEFINITIONS, STANDARD_ROLES
from accounts.models import Role


class Command(BaseCommand):
    help = 'Initialize default roles for the system'

    def handle(self, *args, **options):
        created_count = 0
        preserved_count = 0

        catalog = {
            **{name: data['description'] for name, data in ROLE_DEFINITIONS.items()},
            **HISTORICAL_ROLES,
        }
        # Les rôles standards d'abord, puis les historiques déjà connus.
        ordered = list(STANDARD_ROLES) + [name for name in HISTORICAL_ROLES if name not in STANDARD_ROLES]

        for name in ordered:
            description = catalog[name]
            role = Role.objects.filter(name=name).first()
            if role is None:
                if name in HISTORICAL_ROLES and name not in STANDARD_ROLES:
                    # Ne pas recréer automatiquement un rôle historique absent.
                    continue
                Role.objects.create(name=name, description=description, is_active=True)
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'Created role: {name}'))
            else:
                preserved_count += 1
                state = 'inactive' if not role.is_active else 'active'
                self.stdout.write(self.style.WARNING(f'Preserved role: {name} ({state})'))

        self.stdout.write(
            self.style.SUCCESS(
                f'Roles initialization completed. Created: {created_count}, Preserved: {preserved_count}'
            )
        )
