#!/usr/bin/env python
"""
Script pour initialiser les permissions de base dans le système.
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.dev')
sys.path.append('/app/src')
django.setup()

from accounts.models import User
from weighing.models import Permission, Role, RolePermission, UserRole

def create_basic_permissions():
    """Créer les permissions de base."""
    permissions_data = [
        # Permissions de pesée
        {'code': 'weighing.view', 'name': 'Voir les pesées', 'description': 'Permission de consulter les pesées'},
        {'code': 'weighing.create', 'name': 'Créer des pesées', 'description': 'Permission de créer de nouvelles pesées'},
        {'code': 'weighing.edit', 'name': 'Modifier les pesées', 'description': 'Permission de modifier les pesées'},
        {'code': 'weighing.delete', 'name': 'Supprimer les pesées', 'description': 'Permission de supprimer les pesées'},
        {'code': 'weighing.complete', 'name': 'Finaliser les pesées', 'description': 'Permission de finaliser les pesées'},
        
        # Permissions de qualité
        {'code': 'quality.view', 'name': 'Voir les analyses qualité', 'description': 'Permission de consulter les analyses qualité'},
        {'code': 'quality.create', 'name': 'Créer des analyses qualité', 'description': 'Permission de créer des analyses qualité'},
        {'code': 'quality.approve', 'name': 'Approuver les analyses', 'description': 'Permission d\'approuver les analyses qualité'},
        {'code': 'quality.reject', 'name': 'Rejeter les analyses', 'description': 'Permission de rejeter les analyses qualité'},
        
        # Permissions de statistiques
        {'code': 'statistics.view', 'name': 'Voir les statistiques', 'description': 'Permission de consulter les statistiques'},
        
        # Permissions d'administration
        {'code': 'admin.users', 'name': 'Gérer les utilisateurs', 'description': 'Permission de gérer les utilisateurs'},
        {'code': 'admin.sites', 'name': 'Gérer les sites', 'description': 'Permission de gérer les sites'},
        {'code': 'admin.tenants', 'name': 'Gérer les tenants', 'description': 'Permission de gérer les tenants'},
    ]
    
    created_permissions = []
    for perm_data in permissions_data:
        permission, created = Permission.objects.get_or_create(
            code=perm_data['code'],
            defaults={
                'name': perm_data['name'],
                'description': perm_data['description']
            }
        )
        if created:
            created_permissions.append(permission)
            print(f"✅ Permission créée: {permission.code}")
        else:
            print(f"ℹ️ Permission existante: {permission.code}")
    
    return created_permissions

def create_basic_roles():
    """Créer les rôles de base."""
    roles_data = [
        {
            'name': 'ADMIN',
            'description': 'Administrateur avec tous les droits',
            'permissions': ['weighing.view', 'weighing.create', 'weighing.edit', 'weighing.delete', 'weighing.complete',
                           'quality.view', 'quality.create', 'quality.approve', 'quality.reject',
                           'statistics.view', 'admin.users', 'admin.sites', 'admin.tenants']
        },
        {
            'name': 'MANAGER',
            'description': 'Gestionnaire avec droits étendus',
            'permissions': ['weighing.view', 'weighing.create', 'weighing.edit', 'weighing.complete',
                           'quality.view', 'quality.create', 'quality.approve', 'quality.reject',
                           'statistics.view']
        },
        {
            'name': 'OPERATOR',
            'description': 'Opérateur avec droits de base',
            'permissions': ['weighing.view', 'weighing.create', 'quality.view', 'quality.create']
        },
        {
            'name': 'VIEWER',
            'description': 'Consultant avec droits de lecture',
            'permissions': ['weighing.view', 'quality.view', 'statistics.view']
        }
    ]
    
    created_roles = []
    for role_data in roles_data:
        role, created = Role.objects.get_or_create(
            name=role_data['name'],
            defaults={
                'description': role_data['description']
            }
        )
        if created:
            created_roles.append(role)
            print(f"✅ Rôle créé: {role.name}")
        else:
            print(f"ℹ️ Rôle existant: {role.name}")
        
        # Assigner les permissions au rôle
        for perm_code in role_data['permissions']:
            try:
                permission = Permission.objects.get(code=perm_code)
                role_permission, created = RolePermission.objects.get_or_create(
                    role=role,
                    permission=permission
                )
                if created:
                    print(f"  ✅ Permission {perm_code} assignée au rôle {role.name}")
            except Permission.DoesNotExist:
                print(f"  ❌ Permission {perm_code} non trouvée")
    
    return created_roles

def assign_admin_role_to_superusers():
    """Assigner le rôle ADMIN à tous les superutilisateurs."""
    try:
        admin_role = Role.objects.get(name='ADMIN')
        superusers = User.objects.filter(is_superuser=True)
        
        for user in superusers:
            user_role, created = UserRole.objects.get_or_create(
                user=user,
                role=admin_role
            )
            if created:
                print(f"✅ Rôle ADMIN assigné à {user.username}")
            else:
                print(f"ℹ️ Rôle ADMIN déjà assigné à {user.username}")
                
    except Role.DoesNotExist:
        print("❌ Rôle ADMIN non trouvé")

def main():
    """Fonction principale."""
    print("🚀 Initialisation des permissions de base...")
    
    # Créer les permissions
    print("\n📋 Création des permissions...")
    create_basic_permissions()
    
    # Créer les rôles
    print("\n👥 Création des rôles...")
    create_basic_roles()
    
    # Assigner le rôle ADMIN aux superutilisateurs
    print("\n🔐 Assignment du rôle ADMIN aux superutilisateurs...")
    assign_admin_role_to_superusers()
    
    print("\n✅ Initialisation terminée!")

if __name__ == '__main__':
    main()
