#!/usr/bin/env python
"""
Script de vérification des migrations Django
Vérifie l'état des migrations et détecte les problèmes potentiels
"""

import os
import sys
import django
from django.core.management import execute_from_command_line
from django.conf import settings
from django.db import connection

def setup_django():
    """Configuration de Django"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.dev')
    django.setup()

def check_migration_status():
    """Vérifie le statut des migrations"""
    print("🔍 Vérification du statut des migrations...")
    
    try:
        execute_from_command_line(['manage.py', 'showmigrations'])
        return True
    except Exception as e:
        print(f"❌ Erreur lors de la vérification des migrations: {e}")
        return False

def check_database_tables():
    """Vérifie les tables de la base de données"""
    print("\n🗄️  Vérification des tables de la base de données...")
    
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_type = 'BASE TABLE'
                ORDER BY table_name;
            """)
            tables = cursor.fetchall()
            
            print(f"  📊 Nombre de tables trouvées: {len(tables)}")
            
            # Vérifier les tables importantes
            important_tables = [
                'django_migrations',
                'auth_user',
                'accounts_user',
                'weighing_pesée',
                'pont_bascule_pontbascule'
            ]
            
            table_names = [table[0] for table in tables]
            
            for table in important_tables:
                if table in table_names:
                    print(f"    ✅ {table}")
                else:
                    print(f"    ❌ {table} - MANQUANTE")
                    
    except Exception as e:
        print(f"❌ Erreur lors de la vérification des tables: {e}")
        return False
    
    return True

def check_duplicate_tables():
    """Vérifie s'il y a des tables en doublon"""
    print("\n🔍 Vérification des doublons de tables...")
    
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT table_name, COUNT(*) as count
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_type = 'BASE TABLE'
                GROUP BY table_name
                HAVING COUNT(*) > 1
                ORDER BY table_name;
            """)
            duplicates = cursor.fetchall()
            
            if duplicates:
                print("  ⚠️  Tables en doublon détectées:")
                for table, count in duplicates:
                    print(f"    🔴 {table} ({count} occurrences)")
                return False
            else:
                print("  ✅ Aucun doublon de table détecté")
                return True
                
    except Exception as e:
        print(f"❌ Erreur lors de la vérification des doublons: {e}")
        return False

def check_migration_consistency():
    """Vérifie la cohérence des migrations"""
    print("\n🔍 Vérification de la cohérence des migrations...")
    
    try:
        with connection.cursor() as cursor:
            # Vérifier les migrations appliquées
            cursor.execute("""
                SELECT app, name, applied 
                FROM django_migrations 
                ORDER BY app, applied;
            """)
            migrations = cursor.fetchall()
            
            print(f"  📊 Nombre de migrations appliquées: {len(migrations)}")
            
            # Vérifier les apps avec des migrations
            apps_with_migrations = set(migration[0] for migration in migrations)
            print(f"  📱 Apps avec migrations: {', '.join(apps_with_migrations)}")
            
            # Vérifier les migrations non appliquées
            cursor.execute("""
                SELECT app, name 
                FROM django_migrations 
                WHERE applied IS NULL;
            """)
            unapplied = cursor.fetchall()
            
            if unapplied:
                print("  ⚠️  Migrations non appliquées:")
                for app, name in unapplied:
                    print(f"    🔴 {app}.{name}")
                return False
            else:
                print("  ✅ Toutes les migrations sont appliquées")
                return True
                
    except Exception as e:
        print(f"❌ Erreur lors de la vérification de cohérence: {e}")
        return False

def main():
    """Fonction principale"""
    print("🔍 Script de vérification des migrations Django")
    print("=" * 50)
    
    # Configuration Django
    setup_django()
    
    success = True
    
    # Vérifications
    if not check_migration_status():
        success = False
    
    if not check_database_tables():
        success = False
    
    if not check_duplicate_tables():
        success = False
    
    if not check_migration_consistency():
        success = False
    
    print("\n" + "=" * 50)
    if success:
        print("✅ Toutes les vérifications sont passées avec succès!")
    else:
        print("❌ Des problèmes ont été détectés. Vérifiez les messages ci-dessus.")
        print("\n💡 Recommandations:")
        print("  1. Exécutez le script cleanup_migrations.py pour nettoyer")
        print("  2. Vérifiez la configuration de la base de données")
        print("  3. Contactez l'administrateur système si nécessaire")

if __name__ == '__main__':
    main()
