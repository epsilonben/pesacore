#!/usr/bin/env python3
"""
Script de test simple pour le système de permissions.
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.dev')
django.setup()

from django.contrib.auth import get_user_model
from weighing.models import Permission, Role, RolePermission, UserRole
from weighing.permissions import PermissionManager, Permissions

User = get_user_model()

def test_permission_system():
    """Test simple du système de permissions."""
    print("🔐 Test du système de permissions")
    print("=" * 50)
    
    # 1. Vérifier les permissions créées
    print("\n1. Vérification des permissions...")
    permissions = Permission.objects.all()
    print(f"   ✅ {permissions.count()} permissions trouvées")
    
    # 2. Vérifier les rôles créés
    print("\n2. Vérification des rôles...")
    roles = Role.objects.all()
    print(f"   ✅ {roles.count()} rôles trouvés")
    
    for role in roles:
        print(f"   👤 {role.display_name} ({role.name})")
    
    # 3. Vérifier les assignations de permissions aux rôles
    print("\n3. Vérification des assignations de permissions...")
    role_permissions = RolePermission.objects.all()
    print(f"   ✅ {role_permissions.count()} assignations trouvées")
    
    for role in roles:
        role_perms = RolePermission.objects.filter(role=role)
        print(f"   🔗 {role.display_name}: {role_perms.count()} permissions")
    
    # 4. Tester la création d'un utilisateur de test
    print("\n4. Test de création d'utilisateur...")
    test_user, created = User.objects.get_or_create(
        username='test_user',
        defaults={
            'email': 'test@example.com',
            'first_name': 'Test',
            'last_name': 'User',
            'is_active': True
        }
    )
    
    if created:
        print("   ✅ Utilisateur de test créé")
    else:
        print("   ℹ️  Utilisateur de test existant")
    
    # 5. Tester l'assignation de rôles
    print("\n5. Test d'assignation de rôles...")
    
    # Assigner le rôle "Opérateur Pesée"
    operateur_role = Role.objects.filter(name='operateur_pesee').first()
    if operateur_role:
        user_role, created = UserRole.objects.get_or_create(
            user=test_user,
            role=operateur_role,
            defaults={'is_active': True}
        )
        
        if created:
            print(f"   ✅ Rôle '{operateur_role.display_name}' assigné à l'utilisateur")
        else:
            print(f"   ℹ️  Rôle '{operateur_role.display_name}' déjà assigné")
    
    # 6. Tester les permissions de l'utilisateur
    print("\n6. Test des permissions utilisateur...")
    user_permissions = PermissionManager.get_user_permissions(test_user)
    user_permission_codes = PermissionManager.get_user_permission_codes(test_user)
    user_roles = PermissionManager.get_user_roles(test_user)
    
    print(f"   📋 {len(user_permissions)} permissions trouvées")
    print(f"   🔑 {len(user_permission_codes)} codes de permissions")
    print(f"   👥 {len(user_roles)} rôles assignés")
    
    # Afficher les rôles
    for role in user_roles:
        print(f"   🎭 {role.display_name}")
    
    # 7. Tester des vérifications de permissions spécifiques
    print("\n7. Test de vérifications de permissions...")
    
    test_permissions = [
        (Permissions.ACCESS_APPLICATION, "Accès à l'application"),
        (Permissions.WEIGHING_VIEW, "Voir les pesées"),
        (Permissions.WEIGHING_CREATE, "Créer des pesées"),
        (Permissions.USER_MANAGEMENT_VIEW, "Voir la gestion des utilisateurs"),
        (Permissions.STOCK_VIEW, "Voir le stock"),
    ]
    
    for perm_code, perm_name in test_permissions:
        has_perm = PermissionManager.has_permission(test_user, perm_code)
        status = "✅" if has_perm else "❌"
        print(f"   {status} {perm_name}: {has_perm}")
    
    # 8. Test de l'utilisateur superuser
    print("\n8. Test de l'utilisateur superuser...")
    superuser = User.objects.filter(is_superuser=True).first()
    if superuser:
        superuser_permissions = PermissionManager.get_user_permission_codes(superuser)
        print(f"   👑 Superuser: {len(superuser_permissions)} permissions")
        
        # Tester quelques permissions
        for perm_code, perm_name in test_permissions:
            has_perm = PermissionManager.has_permission(superuser, perm_code)
            status = "✅" if has_perm else "❌"
            print(f"   {status} {perm_name}: {has_perm}")
    else:
        print("   ⚠️  Aucun superuser trouvé")
    
    print("\n" + "=" * 50)
    print("🎉 Test du système de permissions terminé!")

if __name__ == '__main__':
    try:
        test_permission_system()
    except Exception as e:
        print(f"\n❌ Erreur lors du test: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
