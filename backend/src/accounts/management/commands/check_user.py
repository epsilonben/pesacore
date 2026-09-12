"""
Commande Django pour vérifier un utilisateur et ses permissions.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.contrib.auth import authenticate
from accounts.models import Role, Permission, RolePermission
from sitesmgmt.models import UserSiteAssignment

User = get_user_model()


class Command(BaseCommand):
    help = 'Vérifie un utilisateur et affiche ses informations et permissions'

    def add_arguments(self, parser):
        parser.add_argument('username', type=str, help='Nom d\'utilisateur à vérifier')
        parser.add_argument('--password', type=str, help='Mot de passe à vérifier (optionnel)')

    def handle(self, *args, **options):
        username = options['username']
        password = options.get('password')
        
        try:
            # Vérifier si l'utilisateur existe
            try:
                user = User.objects.get(username=username)
                self.stdout.write(self.style.SUCCESS(f'✅ Utilisateur trouvé: {username}'))
                self.stdout.write(f'   Email: {user.email}')
                self.stdout.write(f'   Actif: {user.is_active}')
                self.stdout.write(f'   Superuser: {user.is_superuser}')
                self.stdout.write(f'   Staff: {user.is_staff}')
            except User.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'❌ Utilisateur "{username}" non trouvé'))
                return
            
            # Vérifier le mot de passe si fourni
            if password:
                authenticated_user = authenticate(username=username, password=password)
                if authenticated_user:
                    self.stdout.write(self.style.SUCCESS('✅ Mot de passe correct'))
                else:
                    self.stdout.write(self.style.ERROR('❌ Mot de passe incorrect'))
            else:
                self.stdout.write(self.style.WARNING('⚠️  Mot de passe non fourni, impossible de vérifier'))
            
            # Afficher les rôles de l'utilisateur
            self.stdout.write('\n📋 Rôles assignés:')
            assignments = UserSiteAssignment.objects.filter(user=user, is_active=True)
            
            if assignments.exists():
                for assignment in assignments:
                    role = assignment.role
                    site = assignment.site
                    self.stdout.write(f'   - {role.name} ({role.description or "Sans description"})')
                    self.stdout.write(f'     Site: {site.name if site else "N/A"}')
                    self.stdout.write(f'     Tenant: {site.tenant.name if site and site.tenant else "N/A"}')
                    
                    # Afficher les permissions du rôle
                    role_permissions = RolePermission.objects.filter(
                        role=role
                    ).select_related('permission')
                    
                    if role_permissions.exists():
                        self.stdout.write(f'     Permissions ({role_permissions.count()}):')
                        for rp in role_permissions:
                            self.stdout.write(f'       - {rp.permission.name} ({rp.access_level})')
                    else:
                        self.stdout.write('     Aucune permission assignée')
            else:
                self.stdout.write('   Aucun rôle assigné')
            
            # Vérifier spécifiquement la permission weighing.update
            self.stdout.write('\n🔍 Vérification de la permission weighing.update:')
            has_permission = False
            
            for assignment in assignments:
                role = assignment.role
                try:
                    permission = Permission.objects.get(name='weighing.update', is_active=True)
                    role_permission = RolePermission.objects.filter(
                        role=role,
                        permission=permission
                    ).first()
                    
                    if role_permission:
                        has_permission = True
                        self.stdout.write(
                            self.style.SUCCESS(
                                f'✅ Permission weighing.update trouvée pour le rôle {role.name} '
                                f'(niveau: {role_permission.access_level})'
                            )
                        )
                        break
                except Permission.DoesNotExist:
                    pass
            
            if not has_permission:
                self.stdout.write(
                    self.style.ERROR('❌ Permission weighing.update non trouvée pour cet utilisateur')
                )
                self.stdout.write('   💡 Exécutez: python manage.py add_operator_permission')
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Erreur: {str(e)}'))
            import traceback
            self.stdout.write(traceback.format_exc())
