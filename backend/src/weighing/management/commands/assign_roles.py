"""
Commande Django pour assigner des rôles aux utilisateurs.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from accounts.models import Role, UserRole
from weighing.permissions import PermissionManager

User = get_user_model()


class Command(BaseCommand):
    help = 'Assigne des rôles aux utilisateurs'

    def add_arguments(self, parser):
        parser.add_argument(
            '--username',
            type=str,
            help='Nom d\'utilisateur',
        )
        parser.add_argument(
            '--role',
            type=str,
            help='Nom du rôle à assigner',
        )
        parser.add_argument(
            '--list-roles',
            action='store_true',
            help='Lister tous les rôles disponibles',
        )
        parser.add_argument(
            '--list-users',
            action='store_true',
            help='Lister tous les utilisateurs',
        )

    def handle(self, *args, **options):
        if options['list_roles']:
            self.list_roles()
            return

        if options['list_users']:
            self.list_users()
            return

        username = options.get('username')
        role_name = options.get('role')

        if not username or not role_name:
            self.stdout.write(
                self.style.ERROR('Veuillez spécifier --username et --role')
            )
            return

        try:
            user = User.objects.get(username=username)
            role = Role.objects.get(name=role_name)
            
            # Assigner le rôle
            user_role = PermissionManager.assign_role(user, role)
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Rôle "{role.display_name}" assigné à l\'utilisateur "{user.username}"'
                )
            )
            
            # Afficher les permissions de l'utilisateur
            permissions = PermissionManager.get_user_permissions(user)
            self.stdout.write(f'Permissions de l\'utilisateur: {len(permissions)}')
            for permission in permissions:
                self.stdout.write(f'  - {permission.name} ({permission.code})')
                
        except User.DoesNotExist:
            self.stdout.write(
                self.style.ERROR(f'Utilisateur "{username}" non trouvé')
            )
        except Role.DoesNotExist:
            self.stdout.write(
                self.style.ERROR(f'Rôle "{role_name}" non trouvé')
            )

    def list_roles(self):
        """Liste tous les rôles disponibles."""
        roles = Role.objects.filter(is_active=True)
        
        self.stdout.write('\nRôles disponibles:')
        for role in roles:
            permissions_count = role.permissions.count()
            users_count = role.users.filter(is_active=True).count()
            self.stdout.write(
                f'  - {role.name} ({role.display_name}) - {permissions_count} permissions, {users_count} utilisateurs'
            )

    def list_users(self):
        """Liste tous les utilisateurs."""
        users = User.objects.filter(is_active=True)
        
        self.stdout.write('\nUtilisateurs disponibles:')
        for user in users:
            roles_count = PermissionManager.get_user_roles(user)
            self.stdout.write(
                f'  - {user.username} ({user.email}) - {len(roles_count)} rôles'
            )
