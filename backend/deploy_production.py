#!/usr/bin/env python
"""
Script de déploiement en production
Ce script va :
1. Vérifier l'environnement de production
2. Appliquer les migrations
3. Collecter les fichiers statiques
4. Créer un superutilisateur si nécessaire
5. Vérifier la santé de l'application
"""

import os
import sys
import django
from django.core.management import execute_from_command_line
from django.conf import settings
from django.contrib.auth import get_user_model

def setup_django():
    """Configuration de Django"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.production')
    django.setup()

def check_environment():
    """Vérifie l'environnement de production"""
    print("🔍 Vérification de l'environnement de production...")
    
    # Vérifier les variables d'environnement critiques
    required_vars = [
        'DATABASE_URL',
        'SECRET_KEY',
        'DEBUG'
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Variables d'environnement manquantes: {', '.join(missing_vars)}")
        return False
    
    # Vérifier que DEBUG est False en production
    if os.getenv('DEBUG', 'False').lower() == 'true':
        print("⚠️  ATTENTION: DEBUG est activé en production!")
        response = input("Voulez-vous continuer? (oui/non): ")
        if response.lower() not in ['oui', 'o', 'yes', 'y']:
            return False
    
    print("✅ Environnement de production vérifié")
    return True

def apply_migrations():
    """Applique les migrations"""
    print("\n🔄 Application des migrations...")
    
    try:
        execute_from_command_line(['manage.py', 'migrate', '--noinput'])
        print("✅ Migrations appliquées avec succès")
        return True
    except Exception as e:
        print(f"❌ Erreur lors de l'application des migrations: {e}")
        return False

def collect_static_files():
    """Collecte les fichiers statiques"""
    print("\n📁 Collecte des fichiers statiques...")
    
    try:
        execute_from_command_line(['manage.py', 'collectstatic', '--noinput', '--clear'])
        print("✅ Fichiers statiques collectés")
        return True
    except Exception as e:
        print(f"❌ Erreur lors de la collecte des fichiers statiques: {e}")
        return False

def create_superuser():
    """Crée un superutilisateur si nécessaire"""
    print("\n👤 Vérification du superutilisateur...")
    
    User = get_user_model()
    
    if User.objects.filter(is_superuser=True).exists():
        print("✅ Superutilisateur existe déjà")
        return True
    
    print("⚠️  Aucun superutilisateur trouvé")
    print("💡 Créez un superutilisateur manuellement avec:")
    print("   python manage.py createsuperuser")
    
    return True

def check_application_health():
    """Vérifie la santé de l'application"""
    print("\n🏥 Vérification de la santé de l'application...")
    
    try:
        # Test de connexion à la base de données
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            if result[0] != 1:
                print("❌ Problème de connexion à la base de données")
                return False
        
        print("✅ Connexion à la base de données OK")
        
        # Vérifier les modèles principaux
        from pont_bascule.models import PontBascule
        from weighing.models import Produit
        from accounts.models import User
        
        pont_count = PontBascule.objects.count()
        produit_count = Produit.objects.count()
        user_count = User.objects.count()
        
        print(f"📊 Ponts bascule: {pont_count}")
        print(f"📊 Produits: {produit_count}")
        print(f"📊 Utilisateurs: {user_count}")
        
        print("✅ Application en bonne santé")
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de la vérification de la santé: {e}")
        return False

def optimize_database():
    """Optimise la base de données"""
    print("\n⚡ Optimisation de la base de données...")
    
    try:
        # VACUUM et ANALYZE pour PostgreSQL
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("VACUUM ANALYZE;")
        
        print("✅ Base de données optimisée")
        return True
    except Exception as e:
        print(f"⚠️  Erreur lors de l'optimisation: {e}")
        return True  # Non critique

def main():
    """Fonction principale"""
    print("🚀 Script de déploiement en production")
    print("=" * 50)
    
    # Configuration Django
    setup_django()
    
    # Confirmation
    response = input("\n⚠️  ATTENTION: Ce script va déployer en production!\n"
                    "Voulez-vous continuer? (oui/non): ")
    
    if response.lower() not in ['oui', 'o', 'yes', 'y']:
        print("❌ Déploiement annulé.")
        return
    
    success = True
    
    # 1. Vérifier l'environnement
    if not check_environment():
        success = False
    
    # 2. Appliquer les migrations
    if success and not apply_migrations():
        success = False
    
    # 3. Collecter les fichiers statiques
    if success and not collect_static_files():
        success = False
    
    # 4. Vérifier le superutilisateur
    if success and not create_superuser():
        success = False
    
    # 5. Vérifier la santé de l'application
    if success and not check_application_health():
        success = False
    
    # 6. Optimiser la base de données
    if success:
        optimize_database()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 Déploiement en production réussi!")
        print("\n📋 Vérifications post-déploiement:")
        print("  1. Testez l'interface web")
        print("  2. Vérifiez les logs d'erreur")
        print("  3. Testez les fonctionnalités critiques")
        print("  4. Surveillez les performances")
        print("\n🔧 Commandes utiles:")
        print("  - Voir les logs: docker-compose logs -f web")
        print("  - Redémarrer: docker-compose restart web")
        print("  - Shell Django: docker-compose exec web python manage.py shell")
    else:
        print("❌ Déploiement échoué!")
        print("Vérifiez les erreurs ci-dessus et réessayez.")

if __name__ == '__main__':
    main()
