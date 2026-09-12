#!/usr/bin/env python
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.db import connection

def check_all_accented_columns():
    cursor = connection.cursor()
    
    # Check all tables for accented columns
    cursor.execute("""
        SELECT table_name, column_name 
        FROM information_schema.columns 
        WHERE table_schema = 'public'
        AND (column_name LIKE '%é%' OR column_name LIKE '%è%' OR column_name LIKE '%à%')
        ORDER BY table_name, column_name;
    """)
    
    all_columns = cursor.fetchall()
    print("Toutes les colonnes avec accents dans la base de données:")
    if all_columns:
        for row in all_columns:
            print(f"  - {row[0]}.{row[1]}")
    else:
        print("  Aucune colonne avec accents trouvée!")
    
    cursor.close()

if __name__ == '__main__':
    check_all_accented_columns()
