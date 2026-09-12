#!/usr/bin/env python3
"""
Script pour supprimer la table weighing_pontbascule existante
"""
import os
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'src.core.settings')
django.setup()

from django.db import connection

def drop_table():
    """Supprime la table weighing_pontbascule existante"""
    cursor = connection.cursor()
    
    try:
        # Supprimer la table
        cursor.execute("DROP TABLE IF EXISTS weighing_pontbascule")
        print("✅ Table weighing_pontbascule supprimée avec succès")
        
        # Vérifier que la table n'existe plus
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_name = 'weighing_pontbascule'
        """)
        
        if not cursor.fetchone():
            print("✅ Vérification : table weighing_pontbascule n'existe plus")
        else:
            print("❌ Erreur : la table existe encore")
            
    except Exception as e:
        print(f"❌ Erreur lors de la suppression : {e}")
    finally:
        cursor.close()

if __name__ == "__main__":
    drop_table()
