"""
Management command to initialize default roles.
"""
from django.core.management.base import BaseCommand
from accounts.models import Role


class Command(BaseCommand):
    help = 'Initialize default roles for the system'

    def handle(self, *args, **options):
        """
        Create default roles if they don't exist.
        """
        roles_data = [
            {
                'name': Role.ADMINISTRATEUR,
                'description': 'Admin Système - Accès complet au système',
                'permissions': ['*']
            },
            {
                'name': Role.SUPERVISEUR,
                'description': 'Superviseur - Gestion des opérations et supervision',
                'permissions': ['view_weighing', 'create_weighing', 'update_weighing', 'delete_weighing', 'manage_users', 'manage_quality', 'view_reports', 'manage_sites']
            },
            {
                'name': Role.OPERATEUR,
                'description': 'Opérateur Pesée - Opérations de pesée quotidiennes',
                'permissions': ['view_weighing', 'create_weighing', 'view_site_data']
            },
            {
                'name': Role.AGENT_QUALITE,
                'description': 'Contrôleur Qualité - Contrôle qualité et validation',
                'permissions': ['view_weighing', 'create_weighing', 'update_weighing', 'manage_quality', 'view_reports']
            },
            {
                'name': Role.STOCK,
                'description': 'Gestionnaire Stock - Gestion des stocks et inventaires',
                'permissions': ['view_stock', 'manage_stock', 'view_reports']
            },
            {
                'name': Role.COMMERCIAL,
                'description': 'Commercial - Gestion commerciale et clients',
                'permissions': ['view_commercial', 'manage_commercial', 'view_reports']
            },
            {
                'name': Role.FINANCE,
                'description': 'Finance - Gestion financière et comptabilité',
                'permissions': ['view_finance', 'manage_finance', 'view_reports']
            },
            {
                'name': Role.TECHNICIEN,
                'description': 'Technicien - Maintenance et support technique',
                'permissions': ['view_technical', 'manage_technical', 'view_reports']
            },
            {
                'name': Role.AUDITEUR,
                'description': 'Auditeur - Audit et conformité',
                'permissions': ['view_audit', 'manage_audit', 'view_reports']
            }
        ]
        
        created_count = 0
        updated_count = 0
        
        for role_data in roles_data:
            role, created = Role.objects.get_or_create(
                name=role_data['name'],
                defaults={
                    'description': role_data['description'],
                    'permissions': role_data['permissions'],
                    'is_active': True
                }
            )
            
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created role: {role.get_name_display()}')
                )
            else:
                # Update existing role
                role.description = role_data['description']
                role.permissions = role_data['permissions']
                role.is_active = True
                role.save()
                updated_count += 1
                self.stdout.write(
                    self.style.WARNING(f'Updated role: {role.get_name_display()}')
                )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Roles initialization completed. Created: {created_count}, Updated: {updated_count}'
            )
        )
