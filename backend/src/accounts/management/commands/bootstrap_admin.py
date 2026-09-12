"""
Management command to bootstrap admin user.
"""
import os
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from sitesmgmt.models import Site, Tenant

User = get_user_model()


class Command(BaseCommand):
    """
    Command to bootstrap admin user and initial data.
    """
    help = 'Bootstrap admin user and initial data for Pesacore API'

    def handle(self, *args, **options):
        """
        Execute the command.
        """
        self.stdout.write('Starting bootstrap process...')

        # Create default tenant if it doesn't exist
        default_tenant, tenant_created = Tenant.objects.get_or_create(
            code='PESACORE',
            defaults={
                'name': 'PESACORE',
                'description': 'Tenant principal Pesacore',
                'contact_email': 'contact@pesacore.app',
                'is_active': True,
            }
        )
        if tenant_created:
            self.stdout.write(
                self.style.SUCCESS(f'Tenant créé: {default_tenant.name} ({default_tenant.code})')
            )
        else:
            self.stdout.write(f'Tenant existant: {default_tenant.name} ({default_tenant.code})')

        # Create default site if it doesn't exist
        default_site, created = Site.objects.get_or_create(
            code='ABJ',
            defaults={
                'name': 'Site Principal Abidjan',
                'tenant': default_tenant,
                'timezone': 'Africa/Abidjan',
                'is_active': True,
                'address': "Abidjan, Côte d'Ivoire",
                'contact_phone': '+22527222444',
                'contact_email': 'contact@pesacore.app',
            }
        )

        if created:
            self.stdout.write(
                self.style.SUCCESS(f'Site créé: {default_site.name} ({default_site.code})')
            )
        else:
            if default_site.tenant_id is None:
                default_site.tenant = default_tenant
                default_site.save(update_fields=['tenant'])
            self.stdout.write(f'Site existant: {default_site.name} ({default_site.code})')

        # Create admin group for the site
        admin_group, group_created = Group.objects.get_or_create(name=f'{default_site.code}_admin')
        if group_created:
            self.stdout.write(
                self.style.SUCCESS(f'Groupe admin créé: {admin_group.name}')
            )

        # Create superuser
        admin_email = os.environ.get('ADMIN_EMAIL', 'admin@pesacore.app')
        admin_password = os.environ.get('ADMIN_PASSWORD', 'password')
        admin_username = os.environ.get('ADMIN_USERNAME', admin_email)

        try:
            admin_user = User.objects.get(username=admin_username)
            self.stdout.write(f'Utilisateur admin existant: {admin_user.username}')
            # S'assurer que le mot de passe connu fonctionne en dev
            if os.environ.get('RESET_ADMIN_PASSWORD', 'false').lower() == 'true':
                admin_user.set_password(admin_password)
                admin_user.is_active = True
                admin_user.is_staff = True
                admin_user.is_superuser = True
                admin_user.save()
                self.stdout.write(self.style.WARNING('Mot de passe admin réinitialisé'))
        except User.DoesNotExist:
            admin_user = User.objects.create_superuser(
                username=admin_username,
                email=admin_email,
                password=admin_password,
            )
            self.stdout.write(
                self.style.SUCCESS(f'Superuser créé: {admin_user.username}')
            )

        # Add admin user to admin group
        if admin_group not in admin_user.groups.all():
            admin_user.groups.add(admin_group)
            self.stdout.write(
                self.style.SUCCESS(f'Utilisateur {admin_user.username} ajouté au groupe admin')
            )

        # Create additional test users if in development
        if os.environ.get('DEBUG', 'False').lower() == 'true':
            self._create_test_users()

        self.stdout.write(
            self.style.SUCCESS('Bootstrap terminé avec succès!')
        )

        # Display credentials
        self.stdout.write('\n' + '=' * 50)
        self.stdout.write('CRÉDENTIALS ADMIN:')
        self.stdout.write(f'Username: {admin_username}')
        self.stdout.write(f'Password: {admin_password}')
        self.stdout.write('=' * 50)

    def _create_test_users(self):
        """
        Create test users for development.
        """
        test_users = [
            {
                'username': 'manager@pesacore.app',
                'email': 'manager@pesacore.app',
                'password': 'password123',
                'is_staff': True,
                'is_superuser': False,
            },
            {
                'username': 'user@pesacore.app',
                'email': 'user@pesacore.app',
                'password': 'password123',
                'is_staff': False,
                'is_superuser': False,
            },
        ]

        for user_data in test_users:
            try:
                user = User.objects.get(username=user_data['username'])
                self.stdout.write(f'Utilisateur test existant: {user.username}')
            except User.DoesNotExist:
                user = User.objects.create_user(
                    username=user_data['username'],
                    email=user_data['email'],
                    password=user_data['password'],
                    is_staff=user_data['is_staff'],
                    is_superuser=user_data['is_superuser'],
                )
                self.stdout.write(
                    self.style.SUCCESS(f'Utilisateur test créé: {user.username}')
                )
