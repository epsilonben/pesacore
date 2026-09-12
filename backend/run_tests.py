#!/usr/bin/env python
"""
Script pour exécuter les tests de l'application weighing.
"""
import os
import sys
import django
from django.core.management import execute_from_command_line

def setup_django():
    """Configuration de Django pour les tests."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
    django.setup()

def run_tests():
    """Exécuter les tests de l'application weighing."""
    setup_django()
    
    # Arguments pour exécuter les tests
    test_args = [
        'manage.py',
        'test',
        'weighing.tests',  # Tests de l'application weighing
        '--verbosity=2',   # Affichage détaillé
        '--keepdb',        # Garder la base de test
        '--parallel',      # Exécution en parallèle si possible
    ]
    
    # Exécuter les tests
    execute_from_command_line(test_args)

def run_specific_test(test_name):
    """Exécuter un test spécifique."""
    setup_django()
    
    test_args = [
        'manage.py',
        'test',
        f'weighing.tests.{test_name}',
        '--verbosity=2',
        '--keepdb',
    ]
    
    execute_from_command_line(test_args)

def run_frontend_integration_tests():
    """Exécuter uniquement les tests d'intégration frontend."""
    setup_django()
    
    test_args = [
        'manage.py',
        'test',
        'weighing.tests.test_frontend_integration.FrontendIntegrationTestCase',
        '--verbosity=2',
        '--keepdb',
    ]
    
    execute_from_command_line(test_args)

def run_endpoint_tests():
    """Exécuter uniquement les tests des endpoints."""
    setup_django()
    
    test_args = [
        'manage.py',
        'test',
        'weighing.tests.test_endpoints.PeséeEndpointsTestCase',
        '--verbosity=2',
        '--keepdb',
    ]
    
    execute_from_command_line(test_args)

if __name__ == '__main__':
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == 'frontend':
            print("🚀 Exécution des tests d'intégration frontend...")
            run_frontend_integration_tests()
        elif command == 'endpoints':
            print("🔧 Exécution des tests des endpoints...")
            run_endpoint_tests()
        elif command == 'specific':
            if len(sys.argv) > 2:
                test_name = sys.argv[2]
                print(f"🎯 Exécution du test spécifique: {test_name}")
                run_specific_test(test_name)
            else:
                print("❌ Veuillez spécifier le nom du test")
                print("Usage: python run_tests.py specific TestClassName.test_method_name")
        else:
            print(f"❌ Commande inconnue: {command}")
            print("Commandes disponibles:")
            print("  python run_tests.py          # Tous les tests")
            print("  python run_tests.py frontend # Tests d'intégration frontend")
            print("  python run_tests.py endpoints # Tests des endpoints")
            print("  python run_tests.py specific TestClassName.test_method_name")
    else:
        print("🧪 Exécution de tous les tests...")
        run_tests()
