#!/usr/bin/env python3
"""
Script pour nettoyer les caractères accentués dans toutes les applications backend
"""

import os
import re
from pathlib import Path

def remove_accents(text):
    """Remplace les caractères accentués par leurs équivalents sans accents"""
    replacements = {
        'à': 'a', 'á': 'a', 'â': 'a', 'ã': 'a', 'ä': 'a', 'å': 'a', 'æ': 'ae',
        'ç': 'c',
        'è': 'e', 'é': 'e', 'ê': 'e', 'ë': 'e',
        'ì': 'i', 'í': 'i', 'î': 'i', 'ï': 'i',
        'ñ': 'n',
        'ò': 'o', 'ó': 'o', 'ô': 'o', 'õ': 'o', 'ö': 'o', 'ø': 'o',
        'ù': 'u', 'ú': 'u', 'û': 'u', 'ü': 'u',
        'ý': 'y', 'ÿ': 'y',
        'À': 'A', 'Á': 'A', 'Â': 'A', 'Ã': 'A', 'Ä': 'A', 'Å': 'A', 'Æ': 'AE',
        'Ç': 'C',
        'È': 'E', 'É': 'E', 'Ê': 'E', 'Ë': 'E',
        'Ì': 'I', 'Í': 'I', 'Î': 'I', 'Ï': 'I',
        'Ñ': 'N',
        'Ò': 'O', 'Ó': 'O', 'Ô': 'O', 'Õ': 'O', 'Ö': 'O', 'Ø': 'O',
        'Ù': 'U', 'Ú': 'U', 'Û': 'U', 'Ü': 'U',
        'Ý': 'Y', 'Ÿ': 'Y'
    }
    
    for accent, replacement in replacements.items():
        text = text.replace(accent, replacement)
    return text

def clean_file(file_path):
    """Nettoie un fichier Python en remplaçant les caractères accentués"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Nettoyer les chaînes de caractères
        # Pattern pour capturer les chaînes de caractères (simples et doubles quotes)
        string_pattern = r'(["\'])([^"\']*?)\1'
        
        def clean_string(match):
            quote = match.group(1)
            string_content = match.group(2)
            cleaned_content = remove_accents(string_content)
            return f'{quote}{cleaned_content}{quote}'
        
        content = re.sub(string_pattern, clean_string, content)
        
        # Nettoyer les commentaires
        comment_pattern = r'#(.*?)$'
        def clean_comment(match):
            comment = match.group(1)
            cleaned_comment = remove_accents(comment)
            return f'#{cleaned_comment}'
        
        content = re.sub(comment_pattern, clean_comment, content, flags=re.MULTILINE)
        
        # Nettoyer les docstrings
        docstring_pattern = r'("""|""")(.*?)\1'
        def clean_docstring(match):
            quote = match.group(1)
            docstring_content = match.group(2)
            cleaned_docstring = remove_accents(docstring_content)
            return f'{quote}{cleaned_docstring}{quote}'
        
        content = re.sub(docstring_pattern, clean_docstring, content, flags=re.DOTALL)
        
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ Nettoyé: {file_path}")
            return True
        else:
            print(f"⏭️  Aucun changement: {file_path}")
            return False
            
    except Exception as e:
        print(f"❌ Erreur lors du nettoyage de {file_path}: {e}")
        return False

def main():
    """Fonction principale"""
    print("🧹 Nettoyage des caractères accentués dans toutes les applications backend...")
    
    # Répertoire source
    src_dir = Path("src")
    
    # Applications à traiter
    apps = [
        "authentication",
        "core", 
        "notifications",
        "pont_bascule",
        "settings",
        "sitesmgmt",
        "weighing"
    ]
    
    total_files = 0
    cleaned_files = 0
    
    for app in apps:
        app_dir = src_dir / app
        if not app_dir.exists():
            print(f"⚠️  Application {app} non trouvée, ignorée")
            continue
            
        print(f"\n📁 Traitement de l'application {app}...")
        
        # Fichiers Python à traiter
        python_files = [
            "models.py",
            "serializers.py", 
            "views.py",
            "admin.py",
            "urls.py",
            "utils.py",
            "validators.py",
            "responses.py"
        ]
        
        for py_file in python_files:
            file_path = app_dir / py_file
            if file_path.exists():
                total_files += 1
                if clean_file(file_path):
                    cleaned_files += 1
        
        # Traiter les migrations
        migrations_dir = app_dir / "migrations"
        if migrations_dir.exists():
            for migration_file in migrations_dir.glob("*.py"):
                if migration_file.name != "__init__.py":
                    total_files += 1
                    if clean_file(migration_file):
                        cleaned_files += 1
    
    print(f"\n🎉 Nettoyage terminé !")
    print(f"📊 Fichiers traités: {total_files}")
    print(f"🧹 Fichiers nettoyés: {cleaned_files}")
    print(f"⏭️  Fichiers inchangés: {total_files - cleaned_files}")

if __name__ == "__main__":
    main()
