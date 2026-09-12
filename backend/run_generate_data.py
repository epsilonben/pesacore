#!/usr/bin/env python3
"""
Script simple pour exécuter la génération de données de test.
Usage: python run_generate_data.py [--count 120] [--clear]
"""

import os
import sys
import django
from django.core.management import execute_from_command_line

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

if __name__ == '__main__':
    # Construire les arguments pour la commande Django
    args = ['manage.py', 'generate_test_data']
    
    # Ajouter les arguments passés au script
    if len(sys.argv) > 1:
        args.extend(sys.argv[1:])
    
    print("=== LANCEMENT DE LA GÉNÉRATION DE DONNÉES DE TEST ===")
    print(f"Arguments: {' '.join(args[2:])}")
    print()
    
    # Exécuter la commande Django
    execute_from_command_line(args)
