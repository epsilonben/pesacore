#!/usr/bin/env python3
"""
Script pour corriger les noms de méthodes avec des tirets
"""

import os
import re

def fix_method_names(file_path):
    """Corriger les noms de méthodes avec des tirets."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Remplacer les tirets par des underscores dans les définitions de méthodes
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
    print("🔧 Correction des noms de méthodes...")
    
    # Fichiers à traiter
    files_to_process = [
        'src/weighing/models.py',
        'src/weighing/serializers.py',
        'src/weighing/views.py',
        'src/weighing/urls.py',
        'src/weighing/admin.py',
        'src/weighing/apps.py'
    ]
    
    for file_path in files_to_process:
        if os.path.exists(file_path):
            fix_method_names(file_path)
        else:
            print(f"⚠️  Fichier non trouvé: {file_path}")
    
    print("\n🎉 Correction terminée!")

if __name__ == "__main__":
    main()
