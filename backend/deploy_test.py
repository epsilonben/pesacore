#!/usr/bin/env python
"""
Script de déploiement test
Ce script va :
1. Vérifier l'état des migrations
2. Appliquer les migrations si nécessaire
3. Créer un superutilisateur de test
4. Vérifier que l'application fonctionne
"""

import os
import sys
import django
from django.core.management import execute_from_command_line
from django.conf import settings
from django.contrib.auth import get_user_model

def setup_django():
    """Configuration de Django"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.dev')
    django.setup()

def check_migrations():
    """Vérifie et applique les migrations"""
    print("🔍 Vérification des migrations...")
    
    try:
        # Vérifier le statut des migrations
        execute_from_command_line(['manage.py', 'showmigrations'])
        
        # Appliquer les migrations si nécessaire
        print("\n🔄 Application des migrations...")
        execute_from_command_line(['manage.py', 'migrate', '--noinput'])
        
        print("✅ Migrations vérifiées et appliquées")
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de la vérification des migrations: {e}")
        return False

def create_test_superuser():
    """Crée un superutilisateur de test"""
    print("\n👤 Création d'un superutilisateur de test...")
    
    User = get_user_model()
    
    # Vérifier si un superutilisateur existe déjà
    if User.objects.filter(is_superuser=True).exists():
        print("  ℹ️  Un superutilisateur existe déjà")
        return True
    
    try:
        # Créer un superutilisateur de test
        user = User.objects.create_superuser(
            username='admin',
            email='admin@test.com',
            password='admin123',
            first_name='Admin',
            last_name='Test'
        )
        print(f"  ✅ Superutilisateur créé: {user.username}")
        return True
        
    except Exception as e:
        print(f"  ❌ Erreur lors de la création du superutilisateur: {e}")
        return False

def create_test_data():
    """Crée des données de test"""
    print("\n📊 Création de données de test...")
    
    try:
        # Importer les modèles nécessaires
        from pont_bascule.models import PontBascule
        from weighing.models import Produit, Client, Fournisseur
        
        # Créer un pont bascule de test
        if not PontBascule.objects.exists():
            pont = PontBascule.objects.create(
                nom='Pont Test',
                code='PT001',
                ip_address='192.168.1.100',
                port=8080,
                is_active=True,
                is_default=True
            )
            print(f"  ✅ Pont bascule créé: {pont.nom}")
        
        # Créer des produits de test
        if not Produit.objects.exists():
            produits = [
                {'nom': 'Anacarde', 'code': 'ANA001', 'type': 'GRAIN', 'unite': 'KG'},
                {'nom': 'Café', 'code': 'CAF001', 'type': 'GRAIN', 'unite': 'KG'},
                {'nom': 'Cacao', 'code': 'CAC001', 'type': 'GRAIN', 'unite': 'KG'},
            ]
            
            for prod_data in produits:
                Produit.objects.create(**prod_data)
            
            print(f"  ✅ {len(produits)} produits créés")
        
        # Créer des clients de test
        if not Client.objects.exists():
            clients = [
                {'nom': 'Client Test 1', 'code': 'CLI001', 'type': 'EXPORTATEUR'},
                {'nom': 'Client Test 2', 'code': 'CLI002', 'type': 'IMPORTATEUR'},
            ]
            
            for client_data in clients:
                Client.objects.create(**client_data)
            
            print(f"  ✅ {len(clients)} clients créés")
        
        # Créer des fournisseurs de test
        if not Fournisseur.objects.exists():
            fournisseurs = [
                {'nom': 'Fournisseur Test 1', 'code': 'FOU001', 'cooperative': 'Coop Test 1'},
                {'nom': 'Fournisseur Test 2', 'code': 'FOU002', 'cooperative': 'Coop Test 2'},
            ]
            
            for four_data in fournisseurs:
                Fournisseur.objects.create(**four_data)
            
            print(f"  ✅ {len(fournisseurs)} fournisseurs créés")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Erreur lors de la création des données de test: {e}")
        return False

def test_application():
    """Teste que l'application fonctionne"""
    print("\n🧪 Test de l'application...")
    
    try:
        # Test de connexion à la base de données
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            if result[0] == 1:
                print("  ✅ Connexion à la base de données OK")
            else:
                print("  ❌ Problème de connexion à la base de données")
                return False
        
        # Test des modèles principaux
        from pont_bascule.models import PontBascule
        from weighing.models import Produit
        from accounts.models import User
        
        pont_count = PontBascule.objects.count()
        produit_count = Produit.objects.count()
        user_count = User.objects.count()
        
        print(f"  📊 Ponts bascule: {pont_count}")
        print(f"  📊 Produits: {produit_count}")
        print(f"  📊 Utilisateurs: {user_count}")
        
        if pont_count > 0 and produit_count > 0 and user_count > 0:
            print("  ✅ Données de test présentes")
            return True
        else:
            print("  ⚠️  Données de test manquantes")
            return False
            
    except Exception as e:
        print(f"  ❌ Erreur lors du test de l'application: {e}")
        return False

def main():
    """Fonction principale"""
    print("🚀 Script de déploiement test")
    print("=" * 40)
    
    # Configuration Django
    setup_django()
    
    success = True
    
    # 1. Vérifier les migrations
    if not check_migrations():
        success = False
    
    # 2. Créer un superutilisateur de test
    if not create_test_superuser():
        success = False
    
    # 3. Créer des données de test
    if not create_test_data():
        success = False
    
    # 4. Tester l'application
    if not test_application():
        success = False
    
    print("\n" + "=" * 40)
    if success:
        print("🎉 Déploiement test réussi!")
        print("\n📋 Informations de connexion:")
        print("  👤 Utilisateur: admin")
        print("  🔑 Mot de passe: admin123")
        print("  🌐 URL: http://localhost:8000")
        print("\n💡 Prochaines étapes:")
        print("  1. Testez l'interface web")
        print("  2. Vérifiez les fonctionnalités principales")
        print("  3. Déployez en production si tout est OK")
    else:
        print("❌ Déploiement test échoué!")
        print("Vérifiez les erreurs ci-dessus et réessayez.")

if __name__ == '__main__':
    main()
