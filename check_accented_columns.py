#!/usr/bin/env python
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.db import connection

def check_accented_columns():
    cursor = connection.cursor()
    
    # Check weighing_pesee table
    cursor.execute("""
        SELECT column_name 
        FROM information_schema.columns 
        WHERE table_name = 'weighing_pesee' 
        AND (column_name LIKE '%é%' OR column_name LIKE '%è%' OR column_name LIKE '%à%')
        ORDER BY column_name;
    """)
    
    pesee_columns = cursor.fetchall()
    print("Colonnes avec accents dans weighing_pesee:")
    for row in pesee_columns:
        print(f"  - {row[0]}")
    
    # Check weighing_ticket table
    cursor.execute("""
        SELECT column_name 
        FROM information_schema.columns 
        WHERE table_name = 'weighing_ticket' 
        AND (column_name LIKE '%é%' OR column_name LIKE '%è%' OR column_name LIKE '%à%')
        ORDER BY column_name;
    """)
    
    ticket_columns = cursor.fetchall()
    print("\nColonnes avec accents dans weighing_ticket:")
    for row in ticket_columns:
        print(f"  - {row[0]}")
    
    cursor.close()

if __name__ == '__main__':
    check_accented_columns()
