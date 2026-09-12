#!/usr/bin/env python3
"""
Configuration pour les tests de site par défaut.
"""
import os
import sys

# Ajouter le répertoire src au path Python
src_path = os.path.join(os.path.dirname(__file__), 'src')
sys.path.insert(0, src_path)

# Configuration des variables d'environnement pour les tests
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
os.environ.setdefault('DJANGO_ENV', 'test')

# Configuration de la base de données de test
os.environ.setdefault('DATABASE_URL', 'sqlite:///test_db.sqlite3')

print(f"🔧 Configuration de test chargée:")
print(f"   - Répertoire source: {src_path}")
print(f"   - Settings Django: {os.environ.get('DJANGO_SETTINGS_MODULE')}")
print(f"   - Environnement: {os.environ.get('DJANGO_ENV')}")
print(f"   - Base de données: {os.environ.get('DATABASE_URL')}")
