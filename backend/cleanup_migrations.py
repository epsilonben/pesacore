#!/usr/bin/env python
"""
Script de nettoyage et d'unification des migrations Django
Ce script va :
1. Supprimer toutes les migrations existantes (sauf __init__.py)
2. Créer de nouvelles migrations initiales pour chaque app
3. Appliquer les nouvelles migrations
"""

import os
import sys
import django
from django.core.management import execute_from_command_line
from django.conf import settings

def setup_django():
    """Configuration de Django"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.dev')
    django.setup()

def get_migration_dirs():
    """Récupère tous les répertoires de migrations"""
    migration_dirs = []
    apps_dir = os.path.join('src')
    
    for app_name in os.listdir(apps_dir):
        app_path = os.path.join(apps_dir, app_name)
        if os.path.isdir(app_path):
            migrations_dir = os.path.join(app_path, 'migrations')
            if os.path.exists(migrations_dir):
                migration_dirs.append((app_name, migrations_dir))
    
    return migration_dirs

def clean_migrations():
    """Supprime toutes les migrations existantes (sauf __init__.py)"""
    print("🧹 Nettoyage des migrations existantes...")
    
    migration_dirs = get_migration_dirs()
    
    for app_name, migrations_dir in migration_dirs:
        print(f"  📁 Nettoyage de {app_name}...")
        
        # Garder seulement __init__.py
        for file_name in os.listdir(migrations_dir):
            if file_name.endswith('.py') and file_name != '__init__.py':
                file_path = os.path.join(migrations_dir, file_name)
                try:
                    os.remove(file_path)
                    print(f"    ❌ Supprimé: {file_name}")
                except OSError as e:
                    print(f"    ⚠️  Erreur lors de la suppression de {file_name}: {e}")

def create_fresh_migrations():
    """Crée de nouvelles migrations initiales"""
    print("\n🔄 Création de nouvelles migrations...")
    
    # Créer les migrations pour chaque app
    migration_dirs = get_migration_dirs()
    
    for app_name, _ in migration_dirs:
        print(f"  📝 Création des migrations pour {app_name}...")
        try:
            execute_from_command_line(['manage.py', 'makemigrations', app_name])
        except Exception as e:
            print(f"    ⚠️  Erreur pour {app_name}: {e}")

def apply_migrations():
    """Applique les nouvelles migrations"""
    print("\n🚀 Application des nouvelles migrations...")
    try:
        execute_from_command_line(['manage.py', 'migrate', '--run-syncdb'])
        print("✅ Migrations appliquées avec succès!")
    except Exception as e:
        print(f"❌ Erreur lors de l'application des migrations: {e}")
        return False
    
    return True

def main():
    """Fonction principale"""
    print("🚀 Script de nettoyage et d'unification des migrations Django")
    print("=" * 60)
    
    # Configuration Django
    setup_django()
    
    # Confirmation
    response = input("\n⚠️  ATTENTION: Ce script va supprimer toutes les migrations existantes!\n"
                    "Voulez-vous continuer? (oui/non): ")
    
    if response.lower() not in ['oui', 'o', 'yes', 'y']:
        print("❌ Opération annulée.")
        return
    
    try:
        # 1. Nettoyer les migrations existantes
        clean_migrations()
        
        # 2. Créer de nouvelles migrations
        create_fresh_migrations()
        
        # 3. Appliquer les migrations
        if apply_migrations():
            print("\n🎉 Nettoyage et unification terminés avec succès!")
            print("\n📋 Prochaines étapes:")
            print("  1. Vérifiez que l'application fonctionne correctement")
            print("  2. Testez les fonctionnalités principales")
            print("  3. Déployez en production si tout est OK")
        else:
            print("\n❌ Échec de l'application des migrations.")
            
    except Exception as e:
        print(f"\n❌ Erreur lors du nettoyage: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
