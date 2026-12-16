"""Assigne un rôle existant à un utilisateur, sans créer de permissions."""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from accounts.models import Role, RolePermission, UserRole
from core.permissions import get_user_permissions, get_user_roles

User = get_user_model()


class Command(BaseCommand):
    help = 'Assigne des rôles aux utilisateurs'

    def add_arguments(self, parser):
        parser.add_argument('--username', type=str, help='Nom d\'utilisateur')
        parser.add_argument('--role', type=str, help='Nom du rôle à assigner')
        parser.add_argument('--list-roles', action='store_true', help='Lister tous les rôles disponibles')
        parser.add_argument('--list-users', action='store_true', help='Lister tous les utilisateurs')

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
            self.stdout.write(self.style.ERROR('Veuillez spécifier --username et --role'))
            return

        try:
            user = User.objects.get(username=username)
            role = Role.objects.get(name=role_name)
        except User.DoesNotExist:
            self.stdout.write(self.style.ERROR(f'Utilisateur "{username}" non trouvé'))
            return
        except Role.DoesNotExist:
            self.stdout.write(self.style.ERROR(f'Rôle "{role_name}" non trouvé'))
            return

        user_role, created = UserRole.objects.get_or_create(
            user=user,
            role=role,
            defaults={'is_active': True},
        )
        if not created and not user_role.is_active:
            self.stdout.write(
                self.style.WARNING(
                    f'Affectation existante désactivée conservée pour {username} / {role_name}'
                )
            )
            return

        self.stdout.write(
            self.style.SUCCESS(
                f'Rôle "{role.name}" {"assigné" if created else "déjà présent"} pour "{user.username}"'
            )
        )
        permissions = get_user_permissions(user)
        self.stdout.write(f'Permissions de l\'utilisateur: {len(permissions)}')
        for permission in permissions:
            self.stdout.write(f'  - {permission.name}')

    def list_roles(self):
        self.stdout.write('\nRôles disponibles:')
        for role in Role.objects.filter(is_active=True):
            permissions_count = RolePermission.objects.filter(role=role).count()
            users_count = UserRole.objects.filter(role=role, is_active=True).count()
            self.stdout.write(
                f'  - {role.name} - {permissions_count} permissions, {users_count} utilisateurs'
            )

    def list_users(self):
        self.stdout.write('\nUtilisateurs disponibles:')
        for user in User.objects.filter(is_active=True):
            roles = get_user_roles(user)
            self.stdout.write(f'  - {user.username} ({user.email}) - {len(roles)} rôles')
