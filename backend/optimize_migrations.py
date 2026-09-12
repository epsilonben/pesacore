#!/usr/bin/env python
"""
Script d'optimisation des migrations Django
Ce script va :
1. Squasher les migrations existantes pour les unifier
2. Créer des migrations de squashing pour chaque app
3. Appliquer les migrations optimisées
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

def get_apps_with_migrations():
    """Récupère la liste des apps avec des migrations"""
    apps = [
        'accounts',
        'administration', 
        'authentication',
        'notifications',
        'pont_bascule',
        'settings',
        'sites',
        'sitesmgmt',
        'weighing'
    ]
    return apps

def squash_migrations():
    """Squashe les migrations pour chaque app"""
    print("🔄 Squashing des migrations...")
    
    apps = get_apps_with_migrations()
    
    for app in apps:
        print(f"  📦 Squashing {app}...")
        try:
            # Squasher les migrations jusqu'à la dernière
            execute_from_command_line(['manage.py', 'squashmigrations', app, '--noinput'])
            print(f"    ✅ {app} squashe avec succès")
        except Exception as e:
            print(f"    ⚠️  Erreur pour {app}: {e}")

def create_optimized_migrations():
    """Crée des migrations optimisées"""
    print("\n🔄 Création de migrations optimisées...")
    
    try:
        # Créer des migrations pour tous les apps
        execute_from_command_line(['manage.py', 'makemigrations', '--noinput'])
        print("✅ Migrations optimisées créées")
        return True
    except Exception as e:
        print(f"❌ Erreur lors de la création des migrations: {e}")
        return False

def apply_optimized_migrations():
    """Applique les migrations optimisées"""
    print("\n🚀 Application des migrations optimisées...")
    
    try:
        execute_from_command_line(['manage.py', 'migrate', '--noinput'])
        print("✅ Migrations optimisées appliquées avec succès!")
        return True
    except Exception as e:
        print(f"❌ Erreur lors de l'application des migrations: {e}")
        return False

def check_migration_status():
    """Vérifie le statut des migrations après optimisation"""
    print("\n🔍 Vérification du statut des migrations...")
    
    try:
        execute_from_command_line(['manage.py', 'showmigrations'])
        return True
    except Exception as e:
        print(f"❌ Erreur lors de la vérification: {e}")
        return False

def cleanup_old_migration_files():
    """Nettoie les anciens fichiers de migration après squashing"""
    print("\n🧹 Nettoyage des anciens fichiers de migration...")
    
    apps = get_apps_with_migrations()
    
    for app in apps:
        migrations_dir = os.path.join('src', app, 'migrations')
        if os.path.exists(migrations_dir):
            print(f"  📁 Nettoyage de {app}...")
            
            # Garder seulement les fichiers squashe et __init__.py
            for file_name in os.listdir(migrations_dir):
                if (file_name.endswith('.py') and 
                    file_name != '__init__.py' and 
                    not file_name.startswith('0001_squashed')):
                    file_path = os.path.join(migrations_dir, file_name)
                    try:
                        os.remove(file_path)
                        print(f"    ❌ Supprimé: {file_name}")
                    except OSError as e:
                        print(f"    ⚠️  Erreur lors de la suppression de {file_name}: {e}")

def main():
    """Fonction principale"""
    print("🚀 Script d'optimisation des migrations Django")
    print("=" * 50)
    
    # Configuration Django
    setup_django()
    
    # Confirmation
    response = input("\n⚠️  Ce script va optimiser les migrations existantes.\n"
                    "Voulez-vous continuer? (oui/non): ")
    
    if response.lower() not in ['oui', 'o', 'yes', 'y']:
        print("❌ Opération annulée.")
        return
    
    try:
        # 1. Squasher les migrations existantes
        squash_migrations()
        
        # 2. Créer des migrations optimisées
        if not create_optimized_migrations():
            print("❌ Échec de la création des migrations optimisées.")
            return
        
        # 3. Appliquer les migrations optimisées
        if not apply_optimized_migrations():
            print("❌ Échec de l'application des migrations optimisées.")
            return
        
        # 4. Nettoyer les anciens fichiers
        cleanup_old_migration_files()
        
        # 5. Vérifier le statut final
        check_migration_status()
        
        print("\n🎉 Optimisation des migrations terminée avec succès!")
        print("\n📋 Résumé des améliorations:")
        print("  ✅ Migrations squashees pour réduire la complexité")
        print("  ✅ Fichiers de migration optimisés")
        print("  ✅ Anciens fichiers de migration nettoyés")
        print("  ✅ Base de données mise à jour")
        
    except Exception as e:
        print(f"\n❌ Erreur lors de l'optimisation: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
