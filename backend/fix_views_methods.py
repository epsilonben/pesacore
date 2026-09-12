#!/usr/bin/env python3
"""
Script pour corriger tous les noms de méthodes avec des tirets dans views.py
"""

import os
import re

def fix_method_names_in_views(file_path):
    """Corriger les noms de méthodes avec des tirets dans views.py."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Remplacer tous les tirets par des underscores dans les définitions de méthodes
        content = re.sub(r'def ([a-zA-Z_][a-zA-Z0-9_-]*)-([a-zA-Z0-9_]+)\(', r'def \1_\2(', content)
        
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ Corrigé: {file_path}")
        else:
            print(f"⏭️  Aucun changement: {file_path}")
            
    except Exception as e:
        print(f"❌ Erreur avec {file_path}: {e}")

def main():
    """Fonction principale."""
    print("🔧 Correction des noms de méthodes dans views.py...")
    
    file_path = 'src/weighing/views.py'
    
    if os.path.exists(file_path):
        fix_method_names_in_views(file_path)
    else:
        print(f"⚠️  Fichier non trouvé: {file_path}")
    
    print("\n🎉 Correction terminée!")

if __name__ == "__main__":
    main()
