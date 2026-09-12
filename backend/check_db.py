#!/usr/bin/env python3
"""
Script pour vérifier les tables de la base de données
"""
import os
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'src.core.settings')
django.setup()

from django.db import connection

def check_tables():
    """Vérifie les tables de la base de données"""
    cursor = connection.cursor()
    
    # Vérifier les tables weighing
    cursor.execute("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public' 
        AND table_name LIKE 'weighing_%'
    """)
    
    weighing_tables = [row[0] for row in cursor.fetchall()]
    print(f"Tables weighing trouvées: {weighing_tables}")
    
    # Vérifier toutes les tables
    cursor.execute("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public'
        ORDER BY table_name
    """)
    
    all_tables = [row[0] for row in cursor.fetchall()]
    print(f"Toutes les tables: {all_tables}")
    
    cursor.close()

if __name__ == "__main__":
    check_tables()
