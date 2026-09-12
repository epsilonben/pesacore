"""
Commande Django pour initialiser les rôles et permissions de la plateforme.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group
from django.db import transaction

from platformmgmt.permissions_data import setup_platform_permissions
from platformmgmt.models import PlatformRole


class Command(BaseCommand):
    help = 'Initialise les rôles et permissions de la plateforme multi-tenant'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Forcer la réinitialisation même si les rôles existent déjà',
        )

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('🚀 Initialisation des rôles et permissions de la plateforme...')
        )

        try:
            with transaction.atomic():
                # Vérifier si les rôles existent déjà
                existing_roles = PlatformRole.objects.count()
                
                if existing_roles > 0 and not options['force']:
                    self.stdout.write(
                        self.style.WARNING(
                            f'⚠️  {existing_roles} rôles existent déjà. '
                            'Utilisez --force pour les réinitialiser.'
                        )
                    )
                    return

                if options['force'] and existing_roles > 0:
                    self.stdout.write(
                        self.style.WARNING('🔄 Suppression des rôles existants...')
                    )
                    PlatformRole.objects.all().delete()
                    # Supprimer aussi les groupes Django correspondants
                    Group.objects.filter(name__startswith='platform_').delete()

                # Initialiser les permissions et rôles
                setup_platform_permissions()

                # Vérifier le résultat
                total_roles = PlatformRole.objects.count()
                total_groups = Group.objects.filter(name__startswith='platform_').count()

                self.stdout.write(
                    self.style.SUCCESS(
                        f'✅ Initialisation terminée !\n'
                        f'   - {total_roles} rôles de plateforme créés\n'
                        f'   - {total_groups} groupes Django créés'
                    )
                )

                # Afficher la liste des rôles créés
                self.stdout.write('\n📋 Rôles créés :')
                for role in PlatformRole.objects.all().order_by('level', 'name'):
                    self.stdout.write(
                        f'   - {role.name} ({role.display_name}) - Niveau {role.level}'
                    )

        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Erreur lors de l\'initialisation: {e}')
            )
            raise
