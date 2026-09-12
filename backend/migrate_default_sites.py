#!/usr/bin/env python3
"""
Script de migration pour appliquer les changements de site par défaut.
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.db import connection
from django.core.management import execute_from_command_line

def run_migrations():
    """Exécuter les migrations Django"""
    print("🔄 Exécution des migrations Django...")
    
    try:
        # Exécuter les migrations pour l'app administration
        execute_from_command_line(['manage.py', 'migrate', 'administration'])
        print("✅ Migrations administration terminées")
        
        # Exécuter les migrations pour l'app sitesmgmt
        execute_from_command_line(['manage.py', 'migrate', 'sitesmgmt'])
        print("✅ Migrations sitesmgmt terminées")
        
    except Exception as e:
        print(f"❌ Erreur lors des migrations: {e}")
        return False
    
    return True

def verify_database_schema():
    """Vérifier que le schéma de la base de données est correct"""
    print("\n🔍 Vérification du schéma de la base de données...")
    
    with connection.cursor() as cursor:
        # Vérifier que la table user_site_assignments existe
        cursor.execute("""
            SELECT column_name, data_type, is_nullable, column_default
            FROM information_schema.columns 
            WHERE table_name = 'user_site_assignments' 
            AND column_name = 'is_default'
        """)
        
        columns = cursor.fetchall()
        
        if not columns:
            print("❌ La colonne 'is_default' n'existe pas dans la table user_site_assignments")
            return False
        
        column_info = columns[0]
        print(f"✅ Colonne 'is_default' trouvée:")
        print(f"   - Type: {column_info[1]}")
        print(f"   - Nullable: {column_info[2]}")
        print(f"   - Défaut: {column_info[3]}")
        
        # Vérifier que l'index existe
        cursor.execute("""
            SELECT indexname, indexdef
            FROM pg_indexes 
            WHERE tablename = 'user_site_assignments' 
            AND indexname LIKE '%is_default%'
        """)
        
        indexes = cursor.fetchall()
        
        if not indexes:
            print("⚠️  L'index sur 'is_default' n'existe pas encore")
        else:
            for index in indexes:
                print(f"✅ Index trouvé: {index[0]}")
        
        return True

def update_existing_assignments():
    """Mettre à jour les assignations existantes pour s'assurer qu'elles ont is_default=False"""
    print("\n🔄 Mise à jour des assignations existantes...")
    
    from administration.models import UserSiteAssignment
    
    # Compter les assignations existantes
    total_assignments = UserSiteAssignment.objects.count()
    print(f"📊 Total des assignations existantes: {total_assignments}")
    
    # Mettre à jour toutes les assignations existantes pour avoir is_default=False
    updated_count = UserSiteAssignment.objects.filter(is_default__isnull=True).update(is_default=False)
    
    if updated_count > 0:
        print(f"✅ {updated_count} assignations mises à jour avec is_default=False")
    else:
        print("✅ Toutes les assignations existantes ont déjà is_default défini")
    
    # Vérifier qu'il n'y a pas d'utilisateurs avec plusieurs sites par défaut
    from django.db.models import Count
    users_with_multiple_defaults = UserSiteAssignment.objects.values('user').annotate(
        default_count=Count('is_default', filter=models.Q(is_default=True))
    ).filter(default_count__gt=1)
    
    if users_with_multiple_defaults.exists():
        print("⚠️  Utilisateurs avec plusieurs sites par défaut détectés:")
        for user_data in users_with_multiple_defaults:
            user_id = user_data['user']
            default_count = user_data['default_count']
            print(f"   - Utilisateur {user_id}: {default_count} sites par défaut")
        
        # Nettoyer en gardant seulement le premier site par défaut par utilisateur
        print("🧹 Nettoyage des sites par défaut multiples...")
        for user_data in users_with_multiple_defaults:
            user_id = user_data['user']
            default_assignments = UserSiteAssignment.objects.filter(
                user_id=user_id, 
                is_default=True
            ).order_by('created_at')
            
            if default_assignments.count() > 1:
                first_default = default_assignments.first()
                cleaned_count = default_assignments.exclude(id=first_default.id).update(is_default=False)
                print(f"   ✅ Utilisateur {user_id}: {cleaned_count} sites par défaut désactivés")
    else:
        print("✅ Aucun utilisateur avec plusieurs sites par défaut")

def test_default_site_functionality():
    """Tester la fonctionnalité de site par défaut"""
    print("\n🧪 Test de la fonctionnalité de site par défaut...")
    
    try:
        from test_default_site_logic import test_default_site_logic
        test_default_site_logic()
        print("✅ Tests de fonctionnalité réussis")
        return True
    except Exception as e:
        print(f"❌ Erreur lors des tests: {e}")
        return False

def main():
    """Fonction principale de migration"""
    print("🚀 Début de la migration des sites par défaut...")
    print("=" * 50)
    
    # Étape 1: Exécuter les migrations Django
    if not run_migrations():
        print("❌ Échec des migrations Django")
        return False
    
    # Étape 2: Vérifier le schéma de la base de données
    if not verify_database_schema():
        print("❌ Échec de la vérification du schéma")
        return False
    
    # Étape 3: Mettre à jour les assignations existantes
    update_existing_assignments()
    
    # Étape 4: Tester la fonctionnalité
    if not test_default_site_functionality():
        print("❌ Échec des tests de fonctionnalité")
        return False
    
    print("\n" + "=" * 50)
    print("🎉 Migration des sites par défaut terminée avec succès !")
    print("\n📋 Résumé des actions effectuées:")
    print("✅ Migrations Django appliquées")
    print("✅ Schéma de base de données vérifié")
    print("✅ Assignations existantes mises à jour")
    print("✅ Fonctionnalité testée et validée")
    print("\n🚀 Le système est maintenant prêt à gérer les sites par défaut !")
    
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
