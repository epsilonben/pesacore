"""
Commande Django pour ajouter la permission weighing.update au rôle Opérateur.
"""
from django.core.management.base import BaseCommand
from accounts.models import Role, Permission, RolePermission
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = 'Ajoute des permissions au rôle Opérateur (weighing.update et weighing.complete par défaut)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--permission',
            type=str,
            nargs='+',
            default=['weighing.update', 'weighing.complete'],
            help='Code(s) de la/les permission(s) à ajouter (défaut: weighing.update weighing.complete)'
        )
        parser.add_argument(
            '--access-level',
            type=str,
            default='write',
            choices=['read', 'write', 'admin'],
            help='Niveau d\'accès à assigner (défaut: write)'
        )

    def handle(self, *args, **options):
        permission_codes = options['permission']
        if isinstance(permission_codes, str):
            permission_codes = [permission_codes]
        access_level = options['access_level']
        
        try:
            # Trouver le rôle Opérateur (peut être OPERATOR, OPERATEUR, ou SITE_OPERATOR)
            role = None
            role_names = ['OPERATOR', 'OPERATEUR', 'SITE_OPERATOR']
            
            self.stdout.write('🔍 Recherche du rôle Opérateur...')
            for role_name in role_names:
                try:
                    role = Role.objects.get(name=role_name, is_active=True)
                    self.stdout.write(
                        self.style.SUCCESS(f'✅ Rôle trouvé: {role.name} ({role.description or "Sans description"})')
                    )
                    break
                except Role.DoesNotExist:
                    continue
            
            if not role:
                self.stdout.write(
                    self.style.ERROR('❌ Aucun rôle Opérateur trouvé avec les noms: OPERATOR, OPERATEUR, SITE_OPERATOR')
                )
                self.stdout.write('📋 Rôles disponibles:')
                for r in Role.objects.filter(is_active=True).order_by('name'):
                    self.stdout.write(f'   - {r.name} ({r.description or "Sans description"})')
                return
            
            # Traiter chaque permission
            admin_user = User.objects.filter(is_superuser=True).first()
            added_count = 0
            skipped_count = 0
            
            for permission_code in permission_codes:
                self.stdout.write(f'\n🔍 Traitement de la permission: {permission_code}')
                
                # Trouver la permission
                try:
                    permission = Permission.objects.get(name=permission_code, is_active=True)
                    self.stdout.write(
                        self.style.SUCCESS(f'✅ Permission trouvée: {permission.name} ({permission.display_name})')
                    )
                except Permission.DoesNotExist:
                    self.stdout.write(
                        self.style.ERROR(f'❌ Permission {permission_code} non trouvée ou inactive.')
                    )
                    self.stdout.write('📋 Permissions disponibles (weighing.*):')
                    for p in Permission.objects.filter(name__startswith='weighing', is_active=True).order_by('name'):
                        self.stdout.write(f'   - {p.name} ({p.display_name})')
                    skipped_count += 1
                    continue
                
                # Vérifier si l'association existe déjà
                existing = RolePermission.objects.filter(role=role, permission=permission).first()
                if existing:
                    self.stdout.write(
                        self.style.WARNING(
                            f'⚠️  La permission {permission.name} est déjà assignée au rôle {role.name} '
                            f'(niveau d\'accès: {existing.access_level})'
                        )
                    )
                    # Proposer de mettre à jour le niveau d'accès si différent
                    if existing.access_level != access_level:
                        self.stdout.write(
                            f'   💡 Niveau d\'accès actuel: {existing.access_level}, demandé: {access_level}'
                        )
                    skipped_count += 1
                    continue
                
                # Créer l'association
                role_permission = RolePermission.objects.create(
                    role=role,
                    permission=permission,
                    access_level=access_level,
                    granted_by=admin_user
                )
                
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✅ Permission "{permission.name}" ajoutée au rôle "{role.name}" '
                        f'avec le niveau d\'accès "{access_level}"'
                    )
                )
                added_count += 1
            
            # Afficher un résumé
            self.stdout.write(f'\n📊 Résumé:')
            self.stdout.write(f'   Rôle: {role.name}')
            self.stdout.write(f'   Permissions ajoutées: {added_count}')
            self.stdout.write(f'   Permissions déjà présentes: {skipped_count}')
            self.stdout.write(f'   Assigné par: {admin_user.username if admin_user else "Système"}')
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Erreur: {str(e)}')
            )
            import traceback
            self.stdout.write(traceback.format_exc())
