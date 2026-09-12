"""
Commande Django pour générer les permissions et rôles.
"""
from django.core.management.base import BaseCommand
from django.db import transaction
from django.contrib.auth import get_user_model
from accounts.models import Permission, Role, RolePermission, UserRole
from weighing.permissions import ROLE_PERMISSIONS, Permissions

User = get_user_model()


class Command(BaseCommand):
    help = 'Génère les permissions et rôles du système'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Supprime toutes les permissions et rôles existants avant de les recréer',
        )

    def handle(self, *args, **options):
        if options['reset']:
            self.stdout.write('Suppression des permissions et rôles existants...')
            RolePermission.objects.all().delete()
            UserRole.objects.all().delete()
            Permission.objects.all().delete()
            Role.objects.all().delete()

        with transaction.atomic():
            # 1. Créer toutes les permissions
            self.create_permissions()
            
            # 2. Créer tous les rôles
            self.create_roles()
            
            # 3. Assigner les permissions aux rôles
            self.assign_permissions_to_roles()

        self.stdout.write(
            self.style.SUCCESS('Permissions et rôles générés avec succès!')
        )

    def create_permissions(self):
        """Crée toutes les permissions du système."""
        self.stdout.write('Création des permissions...')
        
        # Récupérer toutes les constantes de permissions
        permission_constants = [
            attr for attr in dir(Permissions) 
            if not attr.startswith('_') and isinstance(getattr(Permissions, attr), str)
        ]
        
        created_count = 0
        for constant in permission_constants:
            permission_code = getattr(Permissions, constant)
            
            # Déterminer la catégorie et le niveau d'accès
            category, access_level = self.get_permission_details(permission_code)
            
            permission, created = Permission.objects.get_or_create(
                code=permission_code,
                defaults={
                    'name': self.get_permission_name(permission_code),
                    'description': self.get_permission_description(permission_code),
                    'category': category,
                    'access_level': access_level,
                    'is_active': True
                }
            )
            
            if created:
                created_count += 1
                self.stdout.write(f'  ✓ Permission créée: {permission.name}')
        
        self.stdout.write(f'{created_count} permissions créées.')

    def create_roles(self):
        """Crée tous les rôles du système."""
        self.stdout.write('Création des rôles...')
        
        created_count = 0
        for role_code, role_data in ROLE_PERMISSIONS.items():
            role, created = Role.objects.get_or_create(
                name=role_code,
                defaults={
                    'display_name': role_data['name'],
                    'description': role_data['description'],
                    'is_active': True,
                    'is_system_role': True
                }
            )
            
            if created:
                created_count += 1
                self.stdout.write(f'  ✓ Rôle créé: {role.display_name}')
        
        self.stdout.write(f'{created_count} rôles créés.')

    def assign_permissions_to_roles(self):
        """Assigne les permissions aux rôles."""
        self.stdout.write('Assignation des permissions aux rôles...')
        
        assigned_count = 0
        for role_code, role_data in ROLE_PERMISSIONS.items():
            try:
                role = Role.objects.get(name=role_code)
                permissions = role_data.get('permissions', [])
                
                for permission_code in permissions:
                    try:
                        permission = Permission.objects.get(code=permission_code)
                        
                        # Déterminer le niveau d'accès
                        access_level = self.get_permission_access_level(permission_code)
                        
                        role_permission, created = RolePermission.objects.get_or_create(
                            role=role,
                            permission=permission,
                            defaults={
                                'access_level': access_level,
                                'granted_by': None  # Système
                            }
                        )
                        
                        if created:
                            assigned_count += 1
                            
                    except Permission.DoesNotExist:
                        self.stdout.write(
                            self.style.WARNING(f'  ⚠ Permission non trouvée: {permission_code}')
                        )
                
                self.stdout.write(f'  ✓ Rôle {role.display_name}: {len(permissions)} permissions')
                
            except Role.DoesNotExist:
                self.stdout.write(
                    self.style.ERROR(f'  ✗ Rôle non trouvé: {role_code}')
                )
        
        self.stdout.write(f'{assigned_count} assignations de permissions créées.')

    def get_permission_details(self, permission_code):
        """Détermine la catégorie et le niveau d'accès d'une permission."""
        parts = permission_code.split('.')
        category = parts[0].upper()
        
        # Déterminer le niveau d'accès basé sur l'action
        if len(parts) > 1:
            action = parts[1]
            if action in ['view', 'read']:
                access_level = 'READ'
            elif action in ['create', 'add']:
                access_level = 'WRITE'
            elif action in ['edit', 'update', 'modify']:
                access_level = 'WRITE'
            elif action in ['delete', 'remove']:
                access_level = 'DELETE'
            elif action in ['manage', 'assign', 'approve', 'reject']:
                access_level = 'ADMIN'
            else:
                access_level = 'READ'
        else:
            access_level = 'READ'
        
        return category, access_level

    def get_permission_name(self, permission_code):
        """Génère un nom lisible pour une permission."""
        parts = permission_code.split('.')
        category = parts[0].replace('_', ' ').title()
        action = parts[1] if len(parts) > 1 else 'Accéder'
        
        action_map = {
            'view': 'Voir',
            'create': 'Créer',
            'edit': 'Modifier',
            'delete': 'Supprimer',
            'manage': 'Gérer',
            'assign': 'Assigner',
            'approve': 'Approuver',
            'reject': 'Rejeter',
            'export': 'Exporter',
            'print': 'Imprimer',
            'email': 'Envoyer par email',
            'switch': 'Changer',
            'logs': 'Consulter les logs',
            'reports': 'Générer des rapports'
        }
        
        action_display = action_map.get(action, action.title())
        return f"{action_display} {category}"

    def get_permission_description(self, permission_code):
        """Génère une description pour une permission."""
        parts = permission_code.split('.')
        category = parts[0].replace('_', ' ').title()
        action = parts[1] if len(parts) > 1 else 'accéder'
        
        action_map = {
            'view': 'Consulter',
            'create': 'Créer de nouveaux éléments',
            'edit': 'Modifier les éléments existants',
            'delete': 'Supprimer des éléments',
            'manage': 'Gérer et administrer',
            'assign': 'Assigner et distribuer',
            'approve': 'Approuver et valider',
            'reject': 'Rejeter et refuser',
            'export': 'Exporter des données',
            'print': 'Imprimer des documents',
            'email': 'Envoyer des emails',
            'switch': 'Changer de contexte',
            'logs': 'Consulter les journaux',
            'reports': 'Générer des rapports'
        }
        
        action_display = action_map.get(action, action)
        return f"Permission pour {action_display.lower()} dans le module {category.lower()}"

    def get_permission_access_level(self, permission_code):
        """Détermine le niveau d'accès d'une permission."""
        parts = permission_code.split('.')
        if len(parts) > 1:
            action = parts[1]
            if action in ['view', 'read']:
                return 'READ'
            elif action in ['create', 'add']:
                return 'WRITE'
            elif action in ['edit', 'update', 'modify']:
                return 'WRITE'
            elif action in ['delete', 'remove']:
                return 'DELETE'
            elif action in ['manage', 'assign', 'approve', 'reject']:
                return 'ADMIN'
        
        return 'READ'
