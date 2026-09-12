#!/usr/bin/env python3
"""
Script pour vérifier la structure de la table weighing_pontbascule
"""
import os
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'src.core.settings')
django.setup()

from django.db import connection

def check_table_structure():
    """Vérifie la structure de la table weighing_pontbascule"""
    cursor = connection.cursor()
    
    # Vérifier la structure de la table
    cursor.execute("""
        SELECT column_name, data_type, is_nullable, column_default
        FROM information_schema.columns 
        WHERE table_name = 'weighing_pontbascule'
        ORDER BY ordinal_position
    """)
    
    columns = cursor.fetchall()
    print("Structure de la table weighing_pontbascule:")
    print("=" * 60)
    for col in columns:
        print(f"{col[0]:<30} {col[1]:<20} {col[2]:<10} {col[3] or 'NULL'}")
    
    cursor.close()

if __name__ == "__main__":
    check_table_structure()
