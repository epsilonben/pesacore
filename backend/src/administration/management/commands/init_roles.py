from django.core.management.base import BaseCommand
from accounts.models import Role


class Command(BaseCommand):
    help = 'Initialise les rôles par défaut pour le système'

    def handle(self, *args, **options):
        roles_data = [
            {
                'name': 'ADMINISTRATEUR',
                'description': 'Accès complet au système - Peut gérer tous les utilisateurs, sites et paramètres'
            },
            {
                'name': 'SUPERVISEUR',
                'description': 'Gestion des opérations et supervision - Accès global par site avec restrictions'
            },
            {
                'name': 'OPERATEUR',
                'description': 'Opérations de pesée quotidiennes - Accès limité au site assigné'
            },
            {
                'name': 'AGENT_QUALITE',
                'description': 'Contrôle qualité et validation - Accès limité au site assigné'
            },
            {
                'name': 'STOCK',
                'description': 'Gestion des stocks et inventaires - Accès limité au site assigné'
            },
            {
                'name': 'COMMERCIAL',
                'description': 'Gestion commerciale et clients - Accès limité au site assigné'
            },
            {
                'name': 'FINANCE',
                'description': 'Gestion financière et comptabilité - Accès limité au site assigné'
            },
            {
                'name': 'TECHNICIEN',
                'description': 'Maintenance et support technique - Accès limité au site assigné'
            },
            {
                'name': 'AUDITEUR',
                'description': 'Audit et conformité - Accès limité au site assigné'
            }
        ]

        created_count = 0
        updated_count = 0

        for role_data in roles_data:
            role, created = Role.objects.get_or_create(
                name=role_data['name'],
                defaults={
                    'description': role_data['description'],
                    'is_active': True,
                    'permissions': []  # Permissions vides par défaut
                }
            )
            
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Rôle créé: {role.name}')
                )
            else:
                # Mettre à jour si le rôle existe déjà
                role.description = role_data['description']
                role.is_active = True
                role.save()
                updated_count += 1
                self.stdout.write(
                    self.style.WARNING(f'🔄 Rôle mis à jour: {role.name}')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'\n🎯 Résumé: {created_count} rôles créés, {updated_count} rôles mis à jour'
            )
        )
        
        # Afficher les types d'accès pour chaque rôle
        self.stdout.write('\n📋 Types d\'accès par rôle:')
        for role in Role.objects.all():
            access_type = role.get_access_type()
            if access_type == 'GLOBAL':
                self.stdout.write(f'  🌍 {role.name}: Accès global au système')
            elif access_type == 'SITE_GLOBAL':
                self.stdout.write(f'  🏢 {role.name}: Accès global par site')
            else:
                self.stdout.write(f'  📍 {role.name}: Accès limité au site assigné')
